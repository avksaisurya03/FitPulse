from django.urls import path
from . import views

urlpatterns = [
    path('mark-qr/', views.QRAttendanceAPIView.as_view(), name='mark-qr-attendance'),
]
