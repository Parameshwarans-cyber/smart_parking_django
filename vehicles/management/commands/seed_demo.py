from django.core.management.base import BaseCommand
from parking.models import ParkingSlot
from charging.models import ChargingPoint

class Command(BaseCommand):
    help = "Create sample parking slots and EV charging points"

    def handle(self, *args, **options):
        for prefix, slot_type, count in [("C", "CAR", 10), ("B", "BIKE", 10), ("E", "EV", 5)]:
            for i in range(1, count + 1):
                ParkingSlot.objects.get_or_create(code=f"{prefix}{i:02d}", defaults={"slot_type": slot_type})
        for i in range(1, 4):
            ChargingPoint.objects.get_or_create(code=f"CH{i:02d}", defaults={"location": f"Charging bay {i}", "rate_per_kwh": 15})
        self.stdout.write(self.style.SUCCESS("Demo parking slots and charging points are ready."))
