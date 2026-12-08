from django.contrib import admin
from django.urls import path, include
from vehicles import views as vehicle_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", vehicle_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", vehicle_views.logout_view, name="logout"),
    path("", vehicle_views.dashboard, name="dashboard"),
    path("vehicles/", include("vehicles.urls")),
    path("parking/", include("parking.urls")),
    path("payments/", include("payments.urls")),
    path("charging/", include("charging.urls")),
]
