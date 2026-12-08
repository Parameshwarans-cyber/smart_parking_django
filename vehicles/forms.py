from django import forms
from .models import Customer, Vehicle

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ["name", "phone", "email"]

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ["registration_number", "vehicle_type", "model_name", "is_electric"]
        widgets = {"registration_number": forms.TextInput(attrs={"placeholder": "e.g. TN01AB1234"})}
