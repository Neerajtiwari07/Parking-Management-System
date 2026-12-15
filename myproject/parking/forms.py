import re
from django import forms
from .models import Vehicle, ParkingSlot


class VehicleForm(forms.ModelForm):

    class Meta:
        model = Vehicle
        fields = [
            "vehicle_number",
            "owner_name",
            "contact_number",
            "vehicle_type"
        ]

        widgets = {
            "vehicle_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter Vehicle Number"
            }),
            "owner_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter Owner Name"
            }),
            "contact_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter Contact Number"
            }),
            "vehicle_type": forms.Select(attrs={
                "class": "form-select"
            })
        }

    def clean_vehicle_number(self):
        value = self.cleaned_data["vehicle_number"].strip().upper()

        if not re.fullmatch(r"[A-Z0-9-]{4,20}", value):
            raise forms.ValidationError("Enter a valid vehicle number.")

        return value

    def clean_owner_name(self):
        value = self.cleaned_data["owner_name"].strip()

        if not value:
            raise forms.ValidationError("Owner name is required.")

        return value

    def clean_contact_number(self):
        value = self.cleaned_data["contact_number"].strip()

        if not re.fullmatch(r"\+?\d{10,15}", value):
            raise forms.ValidationError("Enter a valid contact number.")

        return value


class ParkingSlotForm(forms.ModelForm):

    class Meta:
        model = ParkingSlot
        fields = ["slot_number", "vehicle_type"]

        widgets = {
            "slot_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Example: A-101"
            }),
            "vehicle_type": forms.Select(attrs={
                "class": "form-select"
            })
        }

    def clean_slot_number(self):
        return self.cleaned_data["slot_number"].strip().upper()


class ParkingRecordUpdateForm(forms.Form):

    vehicle_number = forms.CharField(
        max_length=20,
        label="Vehicle Number",
        widget=forms.TextInput(attrs={
            "class": "form-control"
        })
    )

    owner_name = forms.CharField(
        max_length=100,
        label="Owner Name",
        widget=forms.TextInput(attrs={
            "class": "form-control"
        })
    )

    contact_number = forms.CharField(
        max_length=15,
        label="Contact Number",
        widget=forms.TextInput(attrs={
            "class": "form-control"
        })
    )

    vehicle_type = forms.ChoiceField(
        choices=Vehicle.VehicleType.choices,
        label="Vehicle Type",
        widget=forms.Select(attrs={
            "class": "form-select"
        })
    )

    slot = forms.ModelChoiceField(
        queryset=ParkingSlot.objects.all(),
        label="Parking Slot",
        widget=forms.Select(attrs={
            "class": "form-select"
        })
    )

    def __init__(self, *args, record=None, **kwargs):
        self.record = record
        super().__init__(*args, **kwargs)

        self.fields["slot"].queryset = ParkingSlot.objects.all().order_by(
            "slot_number"
        )

        if record and not self.is_bound:
            self.initial.update({
                "vehicle_number": record.vehicle.vehicle_number,
                "owner_name": record.vehicle.owner_name,
                "contact_number": record.vehicle.contact_number,
                "vehicle_type": record.vehicle.vehicle_type,
                "slot": record.slot_id
            })

    def clean_vehicle_number(self):
        value = self.cleaned_data["vehicle_number"].strip().upper()

        if not re.fullmatch(r"[A-Z0-9-]{4,20}", value):
            raise forms.ValidationError("Enter a valid vehicle number.")

        existing = Vehicle.objects.filter(vehicle_number=value)

        if self.record:
            existing = existing.exclude(
                pk=self.record.vehicle_id
            )

        if existing.exists():
            raise forms.ValidationError(
                "This vehicle number already exists."
            )

        return value

    def clean_owner_name(self):
        value = self.cleaned_data["owner_name"].strip()

        if not value:
            raise forms.ValidationError("Owner name is required.")

        return value

    def clean_contact_number(self):
        value = self.cleaned_data["contact_number"].strip()

        if not re.fullmatch(r"\+?\d{10,15}", value):
            raise forms.ValidationError("Enter a valid contact number.")

        return value

    def clean(self):
        cleaned_data = super().clean()

        vehicle_type = cleaned_data.get("vehicle_type")
        slot = cleaned_data.get("slot")

        if vehicle_type and slot:

            if slot.vehicle_type != vehicle_type:
                self.add_error(
                    "slot",
                    "Selected slot does not match the vehicle type."
                )

            if (
                self.record
                and self.record.status == "ACTIVE"
                and slot.id != self.record.slot_id
                and slot.status != "AVAILABLE"
            ):
                self.add_error(
                    "slot",
                    "Selected slot is not available."
                )

        return cleaned_data