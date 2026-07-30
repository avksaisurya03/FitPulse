from django.urls import path
from . import views

urlpatterns = [
    path('dashboard-redirect/', views.dashboard_redirect_view, name='dashboard-redirect'),
    path('dashboard/', views.member_dashboard_view, name='member-dashboard'),
    path('batches/available/', views.public_batches_view, name='available-batches-list'),
    path('enroll/<int:batch_id>/', views.enroll_plan_view, name='enroll-plan'),
    
    # Screening bookings
    path('screening/book/', views.book_screening_view, name='book-screening'),
    
    # QR scanner check-in API
    path('attendance/mark-qr/', views.mark_qr_attendance_api, name='mark-qr-attendance'),
    
    # Admin dashboard & controls
    path('admin/dashboard/', views.admin_dashboard_view, name='admin-dashboard'),
    path('admin/screening/<int:pk>/approve/', views.admin_approve_screening_view, name='admin-approve-screening'),
    path('admin/screening/<int:pk>/complete/', views.admin_complete_screening_view, name='admin-complete-screening'),
    
    path('admin/reports/', views.admin_reports_view, name='admin-reports'),
    path('admin/members/', views.admin_members_view, name='admin-members'),
    path('admin/members/<int:pk>/', views.admin_member_detail_view, name='admin-member-detail'),
    path('admin/members/<int:pk>/delete/', views.admin_member_delete_view, name='admin-member-delete'),
    
    path('', views.admin_members_view, name='member-home'),
]