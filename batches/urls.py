from django.urls import path
from .views import BatchScheduleListView,BatchScheduleDetailView,BatchScheduleCreateView,BatchScheduleUpdateView,BatchScheduleDeleteView

urlpatterns = [
    path("", BatchScheduleListView.as_view(), name="batch-home"),
    path("create/", BatchScheduleCreateView.as_view(), name="batch-create"),
    path("<int:pk>/", BatchScheduleDetailView.as_view(), name="batch-detail"),
    path("<int:pk>/edit/", BatchScheduleUpdateView.as_view(), name="batch-update"),
    path("<int:pk>/delete/", BatchScheduleDeleteView.as_view(), name="batch-delete"),
]