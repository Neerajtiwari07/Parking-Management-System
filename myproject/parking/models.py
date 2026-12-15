from django.db import models
import uuid


def generate_parking_token():
    return "PK-" + uuid.uuid4().hex[:8].upper()


class Vehicle(models.Model):

    class VehicleType(models.TextChoices):
        TWO_WHEELER = "TWO_WHEELER", "Two Wheeler"
        FOUR_WHEELER = "FOUR_WHEELER", "Four Wheeler"
        HEAVY_VEHICLE = "HEAVY_VEHICLE", "Heavy Vehicle"

    vehicle_number = models.CharField(max_length=20, unique=True)
    owner_name = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=15)
    vehicle_type = models.CharField(
        max_length=20,
        choices=VehicleType.choices
    )
    registration_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.vehicle_number} - {self.owner_name}"

    class Meta:
        ordering = ["-registration_date"]


class ParkingSlot(models.Model):

    class SlotStatus(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        OCCUPIED = "OCCUPIED", "Occupied"
        RESERVED = "RESERVED", "Reserved"

    slot_number = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(
        max_length=20,
        choices=Vehicle.VehicleType.choices
    )
    status = models.CharField(
        max_length=15,
        choices=SlotStatus.choices,
        default=SlotStatus.AVAILABLE
    )

    def __str__(self):
        return f"{self.slot_number} - {self.get_status_display()}"

    class Meta:
        ordering = ["slot_number"]


class ParkingRecord(models.Model):

    class RecordStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"

    class PaymentStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"

    parking_token = models.CharField(
        max_length=20,
        unique=True,
        default=generate_parking_token,
        editable=False
    )

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="parking_records"
    )

    slot = models.ForeignKey(
        ParkingSlot,
        on_delete=models.PROTECT,
        related_name="parking_records"
    )

    entry_time = models.DateTimeField(auto_now_add=True)
    exit_time = models.DateTimeField(null=True, blank=True)

    parking_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    payment_status = models.CharField(
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )

    status = models.CharField(
        max_length=10,
        choices=RecordStatus.choices,
        default=RecordStatus.ACTIVE
    )

    def __str__(self):
        return f"{self.parking_token} - {self.vehicle.vehicle_number}"

    class Meta:
        ordering = ["-entry_time"]