from django.contrib import admin
from .models import Vehicle, ParkingSlot, ParkingRecord


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle_number",
        "owner_name",
        "contact_number",
        "vehicle_type",
        "registration_date"
    )
    search_fields = ("vehicle_number", "owner_name")
    list_filter = ("vehicle_type", "registration_date")


@admin.register(ParkingSlot)
class ParkingSlotAdmin(admin.ModelAdmin):
    list_display = ("slot_number", "vehicle_type", "status")
    search_fields = ("slot_number",)
    list_filter = ("vehicle_type", "status")


@admin.register(ParkingRecord)
class ParkingRecordAdmin(admin.ModelAdmin):
    list_display = (
        "parking_token",
        "vehicle",
        "slot",
        "entry_time",
        "exit_time",
        "parking_fee",
        "payment_status",
        "status"
    )
    search_fields = ("parking_token", "vehicle__vehicle_number")
    list_filter = ("status", "payment_status")