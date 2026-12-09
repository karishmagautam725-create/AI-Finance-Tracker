from django.contrib import admin
from django.urls import include, path

from .views import RegisterAPIView,LoginAPIView,LogoutAPIVIEW,MeAPIView

urlpatterns = [
    path('register/',RegisterAPIView.as_view()),
    path('login/',LoginAPIView.as_view()), 
    path('logout/',LogoutAPIVIEW.as_view()), 
    path('currentuser/',MeAPIView.as_view()), 
   #Learning only
  

]
