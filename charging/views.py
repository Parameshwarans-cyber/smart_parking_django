from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from decimal import Decimal
from vehicles.models import Vehicle
from .models import ChargingPoint, ChargingSession

@login_required
def charging_dashboard(request):
    points = ChargingPoint.objects.all().order_by("code")
    active = ChargingSession.objects.filter(end_time__isnull=True).select_related("vehicle", "charging_point")
    history = ChargingSession.objects.filter(end_time__isnull=False).select_related("vehicle", "charging_point")[:20]
    return render(request, "charging/dashboard.html", {"points": points, "active": active, "history": history, "vehicles": Vehicle.objects.all()})

@login_required
def start_charging(request):
    if request.method == "POST":
        vehicle = get_object_or_404(Vehicle, pk=request.POST.get("vehicle_id"), is_electric=True)
        point = get_object_or_404(ChargingPoint, pk=request.POST.get("point_id"), is_active=True)
        if point.is_occupied:
            messages.error(request, "That charging point is already in use.")
        elif ChargingSession.objects.filter(vehicle=vehicle, end_time__isnull=True).exists():
            messages.error(request, "This vehicle already has an active charging session.")
        else:
            ChargingSession.objects.create(vehicle=vehicle, charging_point=point)
            messages.success(request, f"Charging started at {point.code}.")
    return redirect("charging:dashboard")

@login_required
def finish_charging(request, session_id):
    session = get_object_or_404(ChargingSession, pk=session_id, end_time__isnull=True)
    if request.method == "POST":
        try:
            kwh = Decimal(request.POST.get("energy_kwh", "0"))
            if kwh <= 0:
                raise ValueError
            session.energy_kwh = kwh
            session.end_time = timezone.now()
            session.amount = (kwh * session.charging_point.rate_per_kwh).quantize(Decimal("0.01"))
            session.save()
            messages.success(request, f"Charging completed. Amount: ₹{session.amount}")
        except Exception:
            messages.error(request, "Enter a valid positive kWh value.")
    return redirect("charging:dashboard")
