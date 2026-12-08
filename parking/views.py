from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import ParkingSlot

@login_required
def slot_list(request):
    slots = ParkingSlot.objects.all().order_by("slot_type", "code")
    return render(request, "parking/slots.html", {"slots": slots})
