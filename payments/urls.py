from django.urls import path
from . import views

urlpatterns = [
    path('list/', views.AdminPaymentListView.as_view(), name='payment-list'),
]
