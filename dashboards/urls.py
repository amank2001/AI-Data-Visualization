from django.urls import path, include
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.dashboard_list, name='dashboard_list'),
    path('create/', views.dashboard_create, name='dashboard_create'),
    path('<int:pk>/', views.dashboard_detail, name='dashboard_detail'),
    path('datasets/', include('datasets.urls')),
    path('ai/', include('visualizations.urls')),
    path("dashboard/<int:pk>/edit/", views.edit_dashboard, name="edit_dashboard"),
    path("dashboard/<int:pk>/delete/", views.delete_dashboard, name="delete_dashboard"),
    path("dataset/<int:pk>/delete/", views.delete_dataset, name="delete_dataset"),
     path("logout/confirm/", views.logout_confirm, name="logout_confirm"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
]
