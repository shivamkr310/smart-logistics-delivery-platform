from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER="CUSTOMER","Customer"; PARTNER="PARTNER","Partner"; ADMIN="ADMIN","Admin"
    role=models.CharField(max_length=20,choices=Role.choices,default=Role.CUSTOMER)
    phone=models.CharField(max_length=20,blank=True)

class CustomerProfile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name="customer_profile")
    address=models.TextField(blank=True)

class DeliveryPartnerProfile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name="partner_profile")
    vehicle_number=models.CharField(max_length=30)
    vehicle_type=models.CharField(max_length=30,default="BIKE")
    is_available=models.BooleanField(default=True)
    rating=models.DecimalField(max_digits=3,decimal_places=2,default=5)
    current_lat=models.DecimalField(max_digits=9,decimal_places=6,null=True,blank=True)
    current_lng=models.DecimalField(max_digits=9,decimal_places=6,null=True,blank=True)
