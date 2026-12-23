from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from accounts.models import DeliveryPartnerProfile, User
from .domain import ETAInput, PartnerUnavailable, calculate_eta, validate_transition
from .models import Assignment, TrackingEvent
from .utils import log_execution


class PartnerSelector:
    def select(self):
        profile = (
            DeliveryPartnerProfile.objects.select_for_update()
            .select_related("user")
            .filter(is_available=True)
            .order_by("-rating", "id")
            .first()
        )
        if profile is None:
            raise PartnerUnavailable("No delivery partner available")
        return profile.user


class OrderService:
    def __init__(self, selector=None):
        self.selector = selector or PartnerSelector()

    @transaction.atomic
    @log_execution
    def assign(self, order, actor, partner=None):
        # Lock the order so two requests cannot assign it at the same time.
        order = type(order).objects.select_for_update().get(pk=order.pk)
        validate_transition(order.status, order.Status.ASSIGNED)

        partner = partner or self.selector.select()
        if partner.role != User.Role.PARTNER:
            raise ValueError("Selected user is not a delivery partner")

        profile = (
            DeliveryPartnerProfile.objects.select_for_update()
            .filter(user=partner)
            .first()
        )
        if profile is None or not profile.is_available:
            raise PartnerUnavailable("Selected delivery partner is not available")

        eta = calculate_eta(ETAInput(float(order.package_weight_kg), order.priority))
        Assignment.objects.create(order=order, partner=partner)
        order.status = order.Status.ASSIGNED
        order.eta_minutes = eta.minutes
        order.estimated_delivery_at = timezone.now() + timedelta(minutes=eta.minutes)
        order.save(update_fields=["status", "eta_minutes", "estimated_delivery_at", "updated_at"])

        TrackingEvent.objects.create(
            order=order,
            status=order.status,
            note="Delivery partner assigned",
            created_by=actor,
        )
        profile.is_available = False
        profile.save(update_fields=["is_available"])
        return order

    @transaction.atomic
    def change_status(self, order, new_status, actor, note=""):
        order = type(order).objects.select_for_update().get(pk=order.pk)
        validate_transition(order.status, new_status)

        assignment = None
        if new_status == order.Status.DELIVERED:
            assignment = Assignment.objects.select_for_update().get(order=order)
            assignment.completed_at = timezone.now()
            assignment.save(update_fields=["completed_at"])
            DeliveryPartnerProfile.objects.filter(user=assignment.partner).update(is_available=True)
            order.delivered_at = timezone.now()

        order.status = new_status
        update_fields = ["status", "updated_at"]
        if order.delivered_at is not None:
            update_fields.append("delivered_at")
        order.save(update_fields=update_fields)
        TrackingEvent.objects.create(
            order=order,
            status=new_status,
            note=note,
            created_by=actor,
        )
        return order
