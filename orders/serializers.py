from rest_framework import serializers
from .models import Order
class OrderSerializer(serializers.ModelSerializer):
    tracking_id=serializers.UUIDField(read_only=True); customer=serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model=Order
        fields=["id","tracking_id","customer","pickup_address","delivery_address","package_weight_kg","priority",
                "status","eta_minutes","estimated_delivery_at","delivered_at","created_at","updated_at"]
    def validate_package_weight_kg(self,v):
        if v<=0 or v>1000: raise serializers.ValidationError("Weight must be 0-1000 kg.")
        return v
    def validate_priority(self,v):
        if v not in (1,2,3): raise serializers.ValidationError("Priority must be 1, 2 or 3.")
        return v
    def create(self,data): return Order.objects.create(customer=self.context["request"].user,**data)
class StatusSerializer(serializers.Serializer):
    status=serializers.ChoiceField(choices=Order.Status.choices); note=serializers.CharField(required=False,allow_blank=True)
class AssignmentSerializer(serializers.Serializer): partner_id=serializers.IntegerField(required=False)
