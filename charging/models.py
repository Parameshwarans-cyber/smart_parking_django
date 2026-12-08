from django.db import models
from django.utils import timezone

class ChargingPoint(models.Model):
    code = models.CharField(max_length=12, unique=True)
    location = models.CharField(max_length=100, blank=True)
    rate_per_kwh = models.DecimalField(max_digits=7, decimal_places=2, default=15)
    is_active = models.BooleanField(default=True)

    @property
    def is_occupied(self):
        return self.charging_sessions.filter(end_time__isnull=True).exists()

    def __str__(self):
        return self.code

class ChargingSession(models.Model):
    vehicle = models.ForeignKey("vehicles.Vehicle", on_delete=models.PROTECT, related_name="charging_sessions")
    charging_point = models.ForeignKey(ChargingPoint, on_delete=models.PROTECT, related_name="charging_sessions")
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    energy_kwh = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    amount = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    is_paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["-start_time"]

    def __str__(self):
        return f"{self.vehicle.registration_number} - {self.charging_point.code}"
