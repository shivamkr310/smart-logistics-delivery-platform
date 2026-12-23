from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from accounts.models import User
from .domain import LogisticsError
from .models import Order
from .serializers import AssignmentSerializer, OrderSerializer, StatusSerializer
from .services import OrderService


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    filterset_fields = ["status", "priority"]
    search_fields = ["tracking_id", "pickup_address", "delivery_address"]
    ordering_fields = ["created_at", "priority", "eta_minutes"]

    def get_queryset(self):
        queryset = Order.objects.select_related("customer", "assignment__partner")
        user = self.request.user
        if user.is_staff or user.role == User.Role.ADMIN:
            return queryset.all()
        if user.role == User.Role.PARTNER:
            return queryset.filter(assignment__partner=user)
        return queryset.filter(customer=user)

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        if request.user.role != User.Role.ADMIN and not request.user.is_staff:
            raise PermissionDenied("Only administrators can assign delivery partners.")

        serializer = AssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        partner = None
        partner_id = serializer.validated_data.get("partner_id")
        if partner_id is not None:
            partner = User.objects.filter(
                pk=partner_id,
                role=User.Role.PARTNER,
            ).first()
            if partner is None:
                return Response({"detail": "Delivery partner not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            order = OrderService().assign(self.get_object(), request.user, partner)
        except (LogisticsError, ValueError) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            OrderSerializer(order, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def status(self, request, pk=None):
        order = self.get_object()
        is_admin = request.user.is_staff or request.user.role == User.Role.ADMIN
        if not is_admin and (
            request.user.role != User.Role.PARTNER
            or not hasattr(order, "assignment")
            or order.assignment.partner_id != request.user.id
        ):
            raise PermissionDenied("Only the assigned delivery partner or an administrator can update status.")

        serializer = StatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            order = OrderService().change_status(
                order,
                serializer.validated_data["status"],
                request.user,
                serializer.validated_data.get("note", ""),
            )
        except LogisticsError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(OrderSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["get"])
    def tracking(self, request, pk=None):
        order = self.get_object()
        events = order.tracking_events.values("status", "note", "created_at")
        return Response(list(events))
