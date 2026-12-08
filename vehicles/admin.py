from django.contrib import admin
from .models import Customer, Vehicle, ParkingSession
admin.site.register(Customer)
admin.site.register(Vehicle)
admin.site.register(ParkingSession)
