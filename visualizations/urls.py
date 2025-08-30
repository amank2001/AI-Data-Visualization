from django.urls import path
from .views import ai_generate_viz, delete_visualization

urlpatterns = [
    path('<int:pk>/generate/', ai_generate_viz, name='ai_generate_viz'),
    path('<int:pk>/delete/', delete_visualization, name='delete_visualization'),
]
