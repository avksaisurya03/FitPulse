from django.urls import path
from . import views

urlpatterns = [
    path("dashboard/", views.TrainerDashboardView.as_view(), name="trainer-dashboard"),
    path("members/<int:pk>/", views.TrainerMemberDetailView.as_view(), name="trainer-member-detail"),
    path("members/<int:pk>/remark/", views.AddTrainerRemarkView.as_view(), name="add-trainer-remark"),
    
    path("", views.TrainerListView.as_view(), name="trainer-home"),
    path("create/", views.TrainerCreateView.as_view(), name="trainer-create"),
    path("<int:pk>/", views.TrainerDetailView.as_view(), name="trainer-detail"),
    path("<int:pk>/edit/", views.TrainerUpdateView.as_view(), name="trainer-update"),
    path("<int:pk>/delete/", views.TrainerDeleteView.as_view(), name="trainer-delete"),
]