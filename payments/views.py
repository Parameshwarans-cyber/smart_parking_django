from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from vehicles.models import ParkingSession
from .models import Payment

@login_required
def payment_create(request, session_id):
    session = get_object_or_404(ParkingSession.objects.select_related("vehicle", "slot"), pk=session_id, status="COMPLETED")
    payment, _ = Payment.objects.get_or_create(parking_session=session, defaults={"amount": session.parking_fee})
    if request.method == "POST" and payment.status != "PAID":
        payment.method = request.POST.get("method", "CASH")
        payment.status = "PAID"
        payment.paid_at = timezone.now()
        payment.save()
        messages.success(request, "Payment recorded successfully.")
        return redirect("payments:receipt", payment_id=payment.pk)
    return render(request, "payments/pay.html", {"payment": payment, "session": session})

@login_required
def receipt(request, payment_id):
    payment = get_object_or_404(Payment.objects.select_related("parking_session__vehicle", "parking_session__slot"), pk=payment_id)
    return render(request, "payments/receipt.html", {"payment": payment})
