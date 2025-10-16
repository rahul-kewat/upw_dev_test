from django.urls import path
from . import views

urlpatterns = [
    path('', views.upload_view, name='upload'),
    path('process', views.process_csv, name='process_csv'),
]
