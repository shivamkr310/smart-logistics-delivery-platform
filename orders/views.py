from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from accounts.models import User
from .models import Order,TrackingEvent
from .serializers import OrderSerializer,StatusSerializer,AssignmentSerializer
from .services import OrderService
from .domain import LogisticsError
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class=OrderSerializer
    filterset_fields=["status","priority"]; search_fields=["tracking_id","pickup_address","delivery_address"]
    ordering_fields=["created_at","priority","eta_minutes"]
    def get_queryset(self):
        q=Order.objects.select_related("customer","assignment__partner").all()
        u=self.request.user
        return q.filter(customer=u) if u.role==User.Role.CUSTOMER else q.filter(assignment__partner=u) if u.role==User.Role.PARTNER else q
    @action(detail=True,methods=["post"])
    def assign(self,request,pk=None):
        if request.user.role not in (User.Role.ADMIN,) and not request.user.is_staff: return Response({"detail":"Admin only"},403)
        data=AssignmentSerializer(data=request.data); data.is_valid(raise_exception=True)
        partner=None
        if data.validated_data.get("partner_id"):
            partner=User.objects.filter(id=data.validated_data["partner_id"],role=User.Role.PARTNER).first()
            if not partner:return Response({"detail":"Partner not found"},404)
        try: order=OrderService().assign(self.get_object(),request.user,partner)
        except LogisticsError as e:return Response({"detail":str(e)},400)
        return Response(OrderSerializer(order,context={"request":request}).data)
    @action(detail=True,methods=["post"])
    def status(self,request,pk=None):
        data=StatusSerializer(data=request.data); data.is_valid(raise_exception=True)
        try: order=OrderService().change_status(self.get_object(),data.validated_data["status"],request.user,data.validated_data.get("note",""))
        except LogisticsError as e:return Response({"detail":str(e)},400)
        return Response(OrderSerializer(order,context={"request":request}).data)
    @action(detail=True,methods=["get"])
    def tracking(self,request,pk=None):
        return Response(list(self.get_object().tracking_events.values("status","note","created_at")))
