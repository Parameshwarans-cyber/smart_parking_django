from django.urls import path
from . import views

app_name = "charging"
urlpatterns = [
    path("", views.charging_dashboard, name="dashboard"),
    path("start/", views.start_charging, name="start"),
    path("finish/<int:session_id>/", views.finish_charging, name="finish"),
]
