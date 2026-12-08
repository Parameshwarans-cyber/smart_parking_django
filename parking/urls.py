from django.urls import path
from . import views

app_name = "parking"
urlpatterns = [path("slots/", views.slot_list, name="slots")]
