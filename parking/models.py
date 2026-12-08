from django.db import models

class ParkingSlot(models.Model):
    class SlotType(models.TextChoices):
        CAR = "CAR", "Car"
        BIKE = "BIKE", "Bike"
        EV = "EV", "EV"

    code = models.CharField(max_length=12, unique=True)
    slot_type = models.CharField(max_length=5, choices=SlotType.choices)
    is_active = models.BooleanField(default=True)

    @property
    def is_occupied(self):
        return self.sessions.filter(status="ACTIVE").exists()

    @property
    def current_session(self):
        return self.sessions.filter(status="ACTIVE").first()

    def __str__(self):
        return f"{self.code} ({self.get_slot_type_display()})"
