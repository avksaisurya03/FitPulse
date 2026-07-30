from django.urls import path
from .views import (
    FitnessPlanListView, FitnessPlanDetailView, FitnessPlanCreateView, FitnessPlanUpdateView, FitnessPlanDeleteView
)

urlpatterns = [
    # Fitness Plans
    path("", FitnessPlanListView.as_view(), name="plan-home"),
    path("create/", FitnessPlanCreateView.as_view(), name="plan-create"),
    path("<int:pk>/", FitnessPlanDetailView.as_view(), name="plan-detail"),
    path("<int:pk>/edit/", FitnessPlanUpdateView.as_view(), name="plan-update"),
    path("<int:pk>/delete/", FitnessPlanDeleteView.as_view(), name="plan-delete"),
]
