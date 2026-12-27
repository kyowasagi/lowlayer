from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('philosophy/', views.philosophy_view, name='philosophy'),
]