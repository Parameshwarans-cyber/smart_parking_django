from django.urls import path
from . import views

app_name = "payments"
urlpatterns = [
    path("create/<int:session_id>/", views.payment_create, name="create"),
    path("receipt/<int:payment_id>/", views.receipt, name="receipt"),
]
