from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from accounts.models import User,DeliveryPartnerProfile
from .models import Order,Assignment,TrackingEvent
from .domain import ETAInput,calculate_eta,validate_transition,PartnerUnavailable
from .utils import log_execution,transaction_context

class PartnerSelector:
    def select(self):
        profile=(DeliveryPartnerProfile.objects.select_related("user")
                 .filter(is_available=True).order_by("-rating","id").first())
        if not profile: raise PartnerUnavailable("No delivery partner available")
        return profile.user

class OrderService:
    def __init__(self,selector=None):
        self.selector=selector or PartnerSelector()

    @transaction.atomic
    @log_execution
    def assign(self,order,actor,partner=None):
        partner=partner or self.selector.select()
        if partner.role!=User.Role.PARTNER: raise ValueError("Invalid partner")
        eta=calculate_eta(ETAInput(float(order.package_weight_kg),order.priority))
        Assignment.objects.update_or_create(order=order,defaults={"partner":partner})
        order.status=Order.Status.ASSIGNED
        order.eta_minutes=eta.minutes
        order.estimated_delivery_at=timezone.now()+timedelta(minutes=eta.minutes)
        order.save()
        TrackingEvent.objects.create(order=order,status=order.status,note="Assigned",created_by=actor)
        DeliveryPartnerProfile.objects.filter(user=partner).update(is_available=False)
        return order

    @transaction.atomic
    def change_status(self,order,new_status,actor,note=""):
        validate_transition(order.status,new_status)
        order.status=new_status
        if new_status==Order.Status.DELIVERED:
            order.delivered_at=timezone.now()
            order.assignment.completed_at=timezone.now()
            order.assignment.save(update_fields=["completed_at"])
            DeliveryPartnerProfile.objects.filter(user=order.assignment.partner).update(is_available=True)
        order.save()
        TrackingEvent.objects.create(order=order,status=new_status,note=note,created_by=actor)
        return order
