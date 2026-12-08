from decimal import Decimal
from math import ceil
from django.db import transaction
from django.utils import timezone
from parking.models import ParkingSlot
from .models import ParkingSession

def slot_type_for_vehicle(vehicle):
    if vehicle.is_electric:
        return ParkingSlot.SlotType.EV
    if vehicle.vehicle_type in ("BIKE", "EV_BIKE"):
        return ParkingSlot.SlotType.BIKE
    return ParkingSlot.SlotType.CAR

@transaction.atomic
def create_parking_session(vehicle):
    if ParkingSession.objects.select_for_update().filter(vehicle=vehicle, status="ACTIVE").exists():
        raise ValueError("This vehicle already has an active parking session.")
    required_type = slot_type_for_vehicle(vehicle)
    slots = ParkingSlot.objects.select_for_update().filter(
        slot_type=required_type, is_active=True
    ).order_by("code")
    slot = next((s for s in slots if not s.is_occupied), None)
    if not slot:
        raise ValueError(f"No available {required_type.lower()} parking slots.")
    import uuid
    return ParkingSession.objects.create(
        vehicle=vehicle, slot=slot, ticket_code=uuid.uuid4().hex[:10].upper()
    )

def calculate_parking_fee(entry_time, exit_time):
    seconds = max(0, (exit_time - entry_time).total_seconds())
    hours = max(1, ceil(seconds / 3600))
    # First hour ₹30; every additional hour ₹20.
    return Decimal("30.00") + Decimal(max(0, hours - 1)) * Decimal("20.00")

@transaction.atomic
def close_parking_session(session):
    session = ParkingSession.objects.select_for_update().get(pk=session.pk)
    if session.status != "ACTIVE":
        raise ValueError("This parking session has already been checked out.")
    session.exit_time = timezone.now()
    session.parking_fee = calculate_parking_fee(session.entry_time, session.exit_time)
    session.status = "COMPLETED"
    session.save(update_fields=["exit_time", "parking_fee", "status"])
    return session
