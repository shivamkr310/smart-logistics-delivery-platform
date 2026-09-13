from django.urls import path
from rest_framework.routers import DefaultRouter
from accounts.views import RegisterView,LoginView,MeView
from orders.views import OrderViewSet
from rest_framework_simplejwt.views import TokenRefreshView
r=DefaultRouter(); r.register("orders",OrderViewSet,basename="order")
urlpatterns=[path("auth/register/",RegisterView.as_view()),path("auth/token/",LoginView.as_view()),
path("auth/token/refresh/",TokenRefreshView.as_view()),path("auth/me/",MeView.as_view())]+r.urls
