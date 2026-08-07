from django.urls import path
from . import views

urlpatterns = [
    path('book/', views.BookScreeningView.as_view(), name='book-screening'),
    
    # Generic status update routes
    path('<int:pk>/approve/', views.ApproveScreeningView.as_view(), name='approve-screening'),
    path('<int:pk>/start/', views.StartScreeningView.as_view(), name='start-screening'),
    path('<int:pk>/complete/', views.CompleteScreeningView.as_view(), name='complete-screening'),
    path('<int:pk>/reject/', views.RejectScreeningView.as_view(), name='reject-screening'),
    path('<int:pk>/reschedule/', views.RescheduleScreeningView.as_view(), name='reschedule-screening'),
    
    # For backwards compatibility with admin views
    path('admin/list/', views.AdminScreeningListView.as_view(), name='admin-screenings'),
    path('admin/<int:pk>/approve/', views.ApproveScreeningView.as_view(), name='admin-approve-screening'),
    path('admin/<int:pk>/complete/', views.CompleteScreeningView.as_view(), name='admin-complete-screening'),
    
    # Trainer availability slot management
    path('trainer/slots/', views.TrainerManageSlotsView.as_view(), name='trainer-slots'),
    path('trainer/slots/<int:pk>/delete/', views.TrainerDeleteSlotView.as_view(), name='trainer-delete-slot'),
]
