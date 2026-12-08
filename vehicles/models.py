from django.db import models
from django.utils import timezone

class Customer(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.phone})"

class Vehicle(models.Model):
    class VehicleType(models.TextChoices):
        CAR = "CAR", "Car"
        BIKE = "BIKE", "Bike"
        EV_CAR = "EV_CAR", "Electric car"
        EV_BIKE = "EV_BIKE", "Electric bike"
        OTHER = "OTHER", "Other"

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="vehicles")
    registration_number = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(max_length=10, choices=VehicleType.choices)
    model_name = models.CharField(max_length=80, blank=True)
    is_electric = models.BooleanField(default=False)

    def __str__(self):
        return self.registration_number

class ParkingSession(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Parked"
        COMPLETED = "COMPLETED", "Completed"

    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name="sessions")
    slot = models.ForeignKey("parking.ParkingSlot", on_delete=models.PROTECT, related_name="sessions")
    entry_time = models.DateTimeField(default=timezone.now)
    exit_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)
    parking_fee = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    ticket_code = models.CharField(max_length=24, unique=True)

    class Meta:
        ordering = ["-entry_time"]
        constraints = [
            models.UniqueConstraint(fields=["vehicle"], condition=models.Q(status="ACTIVE"), name="one_active_session_per_vehicle"),
        ]

    def __str__(self):
        return f"{self.ticket_code} - {self.vehicle.registration_number}"
