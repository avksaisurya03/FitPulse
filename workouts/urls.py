from django.urls import path
from . import views

urlpatterns = [
    path("", views.WorkoutCategoryListView.as_view(), name="workout-home"),
    path("create/", views.WorkoutCategoryCreateView.as_view(), name="workout-create"),
    path("<int:pk>/", views.WorkoutCategoryDetailView.as_view(), name="workout-detail"),
    path("<int:pk>/edit/", views.WorkoutCategoryUpdateView.as_view(), name="workout-update"),
    path("<int:pk>/delete/", views.WorkoutCategoryDeleteView.as_view(), name="workout-delete"),
    
    # Exercise management
    path("category/<int:category_id>/exercise/add/", views.ExerciseCreateView.as_view(), name="exercise-create"),
    path("exercise/<int:pk>/delete/", views.ExerciseDeleteView.as_view(), name="exercise-delete"),
]