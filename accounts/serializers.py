from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User,CustomerProfile

class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,min_length=8)
    class Meta:
        model=User
        fields=["username","email","password","first_name","last_name","phone","role"]
    def validate_role(self,v):
        if v==User.Role.ADMIN: raise serializers.ValidationError("Admin registration is disabled.")
        return v
    def create(self,data):
        password=data.pop("password"); user=User.objects.create_user(password=password,**data)
        if user.role==User.Role.CUSTOMER: CustomerProfile.objects.create(user=user)
        return user

class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls,user):
        t=super().get_token(user); t["role"]=user.role; return t

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=["id","username","email","first_name","last_name","phone","role"]
