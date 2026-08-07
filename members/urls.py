from django.urls import path
from . import views

urlpatterns = [
    path('dashboard-redirect/', views.DashboardRedirectView.as_view(), name='dashboard-redirect'),
    path('dashboard/', views.MemberDashboardView.as_view(), name='member-dashboard'),
    path('batches/available/', views.PublicBatchesView.as_view(), name='available-batches-list'),
    path('enroll/<int:batch_id>/', views.EnrollPlanView.as_view(), name='enroll-plan'),
    
    # Admin dashboard & controls
    path('admin/dashboard/', views.AdminDashboardView.as_view(), name='admin-dashboard'),
    path('admin/reports/', views.AdminReportsView.as_view(), name='admin-reports'),
    path('admin/members/', views.AdminMembersView.as_view(), name='admin-members'),
    path('admin/members/<int:pk>/', views.AdminMemberDetailView.as_view(), name='admin-member-detail'),
    path('admin/members/<int:pk>/delete/', views.AdminMemberDeleteView.as_view(), name='admin-member-delete'),
    
    path('', views.AdminMembersView.as_view(), name='member-home'),
]