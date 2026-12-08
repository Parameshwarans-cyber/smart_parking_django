from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from parking.models import ParkingSlot
from payments.models import Payment
from charging.models import ChargingPoint, ChargingSession
from .models import Customer, Vehicle, ParkingSession
from .forms import CustomerForm, VehicleForm
from .services import create_parking_session, close_parking_session

class LoginView(DjangoLoginView):
    template_name = "registration/login.html"

def logout_view(request):
    logout(request)
    return redirect("login")

@login_required
def dashboard(request):
    today = timezone.localdate()
    context = {
        "active_sessions": ParkingSession.objects.filter(status="ACTIVE").select_related("vehicle", "slot", "vehicle__customer"),
        "active_count": ParkingSession.objects.filter(status="ACTIVE").count(),
        "total_slots": ParkingSlot.objects.filter(is_active=True).count(),
        "occupied_slots": sum(1 for s in ParkingSlot.objects.filter(is_active=True) if s.is_occupied),
        "available_slots": sum(1 for s in ParkingSlot.objects.filter(is_active=True) if not s.is_occupied),
        "available_chargers": sum(1 for p in ChargingPoint.objects.filter(is_active=True) if not p.is_occupied),
        "revenue_today": Payment.objects.filter(status="PAID", paid_at__date=today).aggregate(total=Sum("amount"))["total"] or 0,
        "vehicle_count": Vehicle.objects.count(),
        "charging_active": ChargingSession.objects.filter(end_time__isnull=True).count(),
    }
    return render(request, "dashboard.html", context)

@login_required
def vehicle_list(request):
    q = request.GET.get("q", "").strip()
    vehicles = Vehicle.objects.select_related("customer").all()
    if q:
        vehicles = vehicles.filter(registration_number__icontains=q)
    return render(request, "vehicles/list.html", {"vehicles": vehicles, "q": q})

@login_required
def vehicle_create(request):
    customer_form = CustomerForm(request.POST or None)
    vehicle_form = VehicleForm(request.POST or None)
    if request.method == "POST" and customer_form.is_valid() and vehicle_form.is_valid():
        phone = customer_form.cleaned_data["phone"]
        customer, _ = Customer.objects.get_or_create(phone=phone, defaults=customer_form.cleaned_data)
        vehicle = vehicle_form.save(commit=False)
        vehicle.customer = customer
        vehicle.save()
        try:
            session = create_parking_session(vehicle)
            messages.success(request, f"Vehicle registered. Ticket: {session.ticket_code}; assigned slot {session.slot.code}.")
            return redirect("vehicles:list")
        except ValueError as exc:
            messages.warning(request, f"Vehicle saved, but parking entry was not created: {exc}")
            return redirect("vehicles:list")
    return render(request, "vehicles/create.html", {"customer_form": customer_form, "vehicle_form": vehicle_form})

@login_required
def checkout(request, session_id):
    session = get_object_or_404(ParkingSession.objects.select_related("vehicle", "slot"), pk=session_id, status="ACTIVE")
    if request.method == "POST":
        try:
            session = close_parking_session(session)
            return redirect("payments:create", session_id=session.pk)
        except ValueError as exc:
            messages.error(request, str(exc))
    return render(request, "vehicles/checkout.html", {"session": session})
