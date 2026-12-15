from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Vehicle, ParkingSlot, ParkingRecord
from .forms import VehicleForm, ParkingSlotForm
from django.db import transaction
from django.utils import timezone
from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone
from decimal import Decimal
from math import ceil
from .models import Vehicle, ParkingSlot, ParkingRecord
from .forms import VehicleForm, ParkingSlotForm
from django.shortcuts import render, redirect, get_object_or_404
from .forms import VehicleForm, ParkingSlotForm, ParkingRecordUpdateForm
from django.utils.dateparse import parse_date
import sqlite3
from contextlib import closing
from pathlib import Path
from django.conf import settings
from django.db import connection

@login_required
def dashboard(request):
    context = {
        "total_vehicles": Vehicle.objects.count(),
        "total_slots": ParkingSlot.objects.count(),
        "available_slots": ParkingSlot.objects.filter(status="AVAILABLE").count(),
        "occupied_slots": ParkingSlot.objects.filter(status="OCCUPIED").count(),
        "reserved_slots": ParkingSlot.objects.filter(status="RESERVED").count(),
        "active_records": ParkingRecord.objects.filter(status="ACTIVE").count(),
        "completed_records": ParkingRecord.objects.filter(status="COMPLETED").count(),
    }

    return render(request, "parking/dashboard.html", context)


@login_required
def vehicle_list(request):
    query = request.GET.get("q", "").strip()

    vehicles = Vehicle.objects.all()

    if query:
        vehicles = vehicles.filter(
            Q(vehicle_number__icontains=query) |
            Q(owner_name__icontains=query) |
            Q(contact_number__icontains=query)
        )

    return render(request, "parking/vehicle_list.html", {
        "vehicles": vehicles,
        "query": query
    })


@login_required
def vehicle_create(request):
    if request.method == "POST":
        form = VehicleForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Vehicle Registered Successfully!")
            return redirect("vehicle_list")
    else:
        form = VehicleForm()

    return render(request, "parking/vehicle_form.html", {
        "form": form
    })


@login_required
def parking_slot_list(request):
    slots = ParkingSlot.objects.all()

    context = {
        "slots": slots,
        "total_slots": slots.count(),
        "available_slots": slots.filter(status="AVAILABLE").count(),
        "occupied_slots": slots.filter(status="OCCUPIED").count(),
        "reserved_slots": slots.filter(status="RESERVED").count()
    }

    return render(request, "parking/slot_list.html", context)


@login_required
def parking_slot_create(request):
    if request.method == "POST":
        form = ParkingSlotForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Parking Slot Added Successfully!")
            return redirect("parking_slot_list")
    else:
        form = ParkingSlotForm()

    return render(request, "parking/slot_form.html", {
        "form": form
    })
    
@login_required
def vehicle_entry(request):
    if request.method == "POST":
        vehicle_id = request.POST.get("vehicle_id")

        try:
            with transaction.atomic():

                vehicle = Vehicle.objects.select_for_update().filter(
                    id=vehicle_id
                ).first()

                if vehicle is None:
                    messages.error(request, "Vehicle Not Found!")
                    return redirect("vehicle_entry")

                active_record = ParkingRecord.objects.filter(
                    vehicle=vehicle,
                    status="ACTIVE"
                ).exists()

                if active_record:
                    messages.warning(
                        request,
                        "This Vehicle Is Already Parked!"
                    )
                    return redirect("vehicle_entry")

                slot = ParkingSlot.objects.select_for_update().filter(
                    vehicle_type=vehicle.vehicle_type,
                    status="AVAILABLE"
                ).order_by("slot_number").first()

                if slot is None:
                    messages.error(
                        request,
                        "No Available Parking Slot for This Vehicle Type!"
                    )
                    return redirect("vehicle_entry")

                record = ParkingRecord.objects.create(
                    vehicle=vehicle,
                    slot=slot
                )

                slot.status = "OCCUPIED"
                slot.save(update_fields=["status"])

            messages.success(
                request,
                f"Vehicle Entry Successful! Parking Token: {record.parking_token}"
            )

            return redirect("vehicle_entry")

        except (TypeError, ValueError):
            messages.error(request, "Invalid Vehicle Selection!")

    vehicles = Vehicle.objects.all().order_by("vehicle_number")

    active_records = ParkingRecord.objects.filter(
        status="ACTIVE"
    ).select_related("vehicle", "slot").order_by("-entry_time")

    context = {
        "vehicles": vehicles,
        "active_records": active_records
    }

    return render(request, "parking/vehicle_entry.html", context)
@login_required
def vehicle_exit(request):

    rates = {
        "TWO_WHEELER": Decimal("10.00"),
        "FOUR_WHEELER": Decimal("20.00"),
        "HEAVY_VEHICLE": Decimal("40.00")
    }

    if request.method == "POST":
        parking_token = request.POST.get(
            "parking_token", ""
        ).strip().upper()

        if not parking_token:
            messages.error(request, "Please Enter Parking Token!")
            return redirect("vehicle_exit")

        with transaction.atomic():

            record = ParkingRecord.objects.select_for_update().select_related(
                "vehicle"
            ).filter(
                parking_token=parking_token,
                status="ACTIVE"
            ).first()

            if record is None:
                messages.error(request, "Active Parking Record Not Found!")
                return redirect("vehicle_exit")

            exit_time = timezone.now()
            duration = exit_time - record.entry_time

            if duration.total_seconds() < 0:
                messages.error(request, "Invalid Parking Duration!")
                return redirect("vehicle_exit")

            hourly_rate = rates.get(record.vehicle.vehicle_type)

            if hourly_rate is None:
                messages.error(request, "Vehicle Type Rate Not Configured!")
                return redirect("vehicle_exit")

            hours = max(1, ceil(duration.total_seconds() / 3600))
            parking_fee = hourly_rate * Decimal(hours)

            slot = ParkingSlot.objects.select_for_update().get(
                id=record.slot_id
            )

            record.exit_time = exit_time
            record.parking_fee = parking_fee
            record.status = "COMPLETED"
            record.payment_status = "PENDING"

            record.save(update_fields=[
                "exit_time",
                "parking_fee",
                "status",
                "payment_status"
            ])

            slot.status = "AVAILABLE"
            slot.save(update_fields=["status"])

        messages.success(
            request,
            f"Vehicle Exit Successful! Total Parking Fee: Rs. {parking_fee}"
        )

        return redirect("vehicle_exit")

    active_records = ParkingRecord.objects.filter(
        status="ACTIVE"
    ).select_related("vehicle", "slot").order_by("-entry_time")

    return render(request, "parking/vehicle_exit.html", {
        "active_records": active_records
    })
    
@login_required
def parking_fee_management(request):

    if request.method == "POST":
        record_id = request.POST.get("record_id")

        try:
            record_id = int(record_id)

            with transaction.atomic():
                record = ParkingRecord.objects.select_for_update().filter(
                    id=record_id,
                    status="COMPLETED"
                ).first()

                if record is None:
                    messages.error(request, "Completed Parking Record Not Found!")

                elif record.payment_status == "PAID":
                    messages.warning(request, "Payment Already Completed!")

                else:
                    record.payment_status = "PAID"
                    record.save(update_fields=["payment_status"])

                    messages.success(request, "Payment Marked as Paid Successfully!")

        except (TypeError, ValueError):
            messages.error(request, "Invalid Parking Record!")

        return redirect("parking_fee_management")

    records = ParkingRecord.objects.filter(
        status="COMPLETED"
    ).select_related("vehicle", "slot").order_by("-exit_time")

    total_fee = records.aggregate(
        total=Sum("parking_fee")
    )["total"] or Decimal("0.00")

    collected_amount = records.filter(
        payment_status="PAID"
    ).aggregate(
        total=Sum("parking_fee")
    )["total"] or Decimal("0.00")

    pending_amount = records.filter(
        payment_status="PENDING"
    ).aggregate(
        total=Sum("parking_fee")
    )["total"] or Decimal("0.00")

    context = {
        "records": records,
        "total_fee": total_fee,
        "collected_amount": collected_amount,
        "pending_amount": pending_amount
    }

    return render(request, "parking/parking_fee.html", context)
@login_required
def vehicle_search(request):
    query = request.GET.get("q", "").strip()

    vehicles = Vehicle.objects.prefetch_related(
        "parking_records__slot"
    ).all()

    if query:
        vehicles = vehicles.filter(
            Q(vehicle_number__icontains=query)
            | Q(owner_name__icontains=query)
            | Q(parking_records__parking_token__icontains=query)
            | Q(parking_records__slot__slot_number__icontains=query)
        ).distinct()

    vehicles = vehicles.order_by("-registration_date")

    context = {
        "vehicles": vehicles,
        "query": query
    }

    return render(
        request,
        "parking/vehicle_search.html",
        context
    )
    
@login_required
def parking_record_update(request, record_id):
    record = get_object_or_404(
        ParkingRecord.objects.select_related("vehicle", "slot"),
        id=record_id
    )

    if request.method == "POST":
        form = ParkingRecordUpdateForm(
            request.POST,
            record=record
        )

        if form.is_valid():
            with transaction.atomic():
                locked_record = ParkingRecord.objects.select_for_update().get(
                    id=record.id
                )

                selected_slot = ParkingSlot.objects.select_for_update().get(
                    id=form.cleaned_data["slot"].id
                )

                if (
                    locked_record.status == "ACTIVE"
                    and selected_slot.id != locked_record.slot_id
                ):
                    if selected_slot.status != "AVAILABLE":
                        messages.error(request, "Selected slot is no longer available.")
                        return redirect(
                            "parking_record_update",
                            record_id=record.id
                        )

                    old_slot = ParkingSlot.objects.select_for_update().get(
                        id=locked_record.slot_id
                    )

                    old_slot.status = "AVAILABLE"
                    old_slot.save(update_fields=["status"])

                    selected_slot.status = "OCCUPIED"
                    selected_slot.save(update_fields=["status"])

                vehicle = locked_record.vehicle
                vehicle.vehicle_number = form.cleaned_data["vehicle_number"]
                vehicle.owner_name = form.cleaned_data["owner_name"]
                vehicle.contact_number = form.cleaned_data["contact_number"]
                vehicle.vehicle_type = form.cleaned_data["vehicle_type"]
                vehicle.save()

                locked_record.slot = selected_slot
                locked_record.save(update_fields=["slot"])

            messages.success(request, "Parking Record Updated Successfully!")
            return redirect("vehicle_search")

    else:
        form = ParkingRecordUpdateForm(record=record)

    return render(request, "parking/parking_record_update.html", {
        "form": form,
        "record": record
    })
    
@login_required
def parking_reports(request):
    date_value = request.GET.get("date", "").strip()

    selected_date = (
        parse_date(date_value)
        if date_value
        else timezone.localdate()
    )

    if selected_date is None:
        selected_date = timezone.localdate()
        messages.error(request, "Invalid date. Showing today's report.")

    entries = ParkingRecord.objects.filter(
        entry_time__date=selected_date
    ).select_related(
        "vehicle", "slot"
    ).order_by("-entry_time")

    exits = ParkingRecord.objects.filter(
        exit_time__date=selected_date
    ).select_related(
        "vehicle", "slot"
    ).order_by("-exit_time")

    total_entries = entries.count()
    total_exits = exits.count()

    occupied_slots = ParkingSlot.objects.filter(
        status="OCCUPIED"
    ).count()

    available_slots = ParkingSlot.objects.filter(
        status="AVAILABLE"
    ).count()

    total_fee_collected = exits.filter(
        payment_status="PAID"
    ).aggregate(
        total=Sum("parking_fee")
    )["total"] or Decimal("0.00")

    context = {
        "selected_date": selected_date,
        "total_entries": total_entries,
        "total_exits": total_exits,
        "occupied_slots": occupied_slots,
        "available_slots": available_slots,
        "total_fee_collected": total_fee_collected,
        "entries": entries,
        "exits": exits
    }

    return render(request, "parking/parking_reports.html", context)

@login_required
def database_backup(request):

    backup_dir = Path(settings.BASE_DIR) / "database_backups"

    if request.method == "POST":

        if connection.vendor != "sqlite":
            messages.error(request, "Database backup is available only for SQLite.")
            return redirect("database_backup")

        source_path = Path(connection.settings_dict["NAME"])

        if not source_path.is_absolute():
            source_path = Path(settings.BASE_DIR) / source_path

        if not source_path.exists():
            messages.error(request, "Database file not found.")
            return redirect("database_backup")

        try:
            backup_dir.mkdir(parents=True, exist_ok=True)

            timestamp = timezone.localtime().strftime("%Y%m%d_%H%M%S_%f")

            backup_path = backup_dir / f"parking_backup_{timestamp}.sqlite3"

            with closing(sqlite3.connect(str(source_path))) as source_db:
                with closing(sqlite3.connect(str(backup_path))) as backup_db:
                    source_db.backup(backup_db)

            messages.success(request, "Database Backup Created Successfully!")

        except (OSError, sqlite3.Error):
            messages.error(request, "Unable to Create Database Backup.")

        return redirect("database_backup")

    backup_files = []

    if backup_dir.exists():
        for file in sorted(
            backup_dir.glob("parking_backup_*.sqlite3"),
            key=lambda item: item.stat().st_mtime,
            reverse=True
        ):
            try:
                backup_files.append({
                    "name": file.name,
                    "size": round(file.stat().st_size / 1024, 2)
                })
            except OSError:
                continue

    context = {
        "backup_files": backup_files,
        "total_backups": len(backup_files)
    }

    return render(
        request,
        "parking/database_backup.html",
        context
    )
@login_required
def parking_record_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    payment_status = request.GET.get("payment_status", "")

    records = ParkingRecord.objects.select_related(
        "vehicle", "slot"
    ).all()

    if query:
        records = records.filter(
            Q(parking_token__icontains=query)
            | Q(vehicle__vehicle_number__icontains=query)
            | Q(vehicle__owner_name__icontains=query)
            | Q(slot__slot_number__icontains=query)
        )

    if status in ["ACTIVE", "COMPLETED"]:
        records = records.filter(status=status)

    if payment_status in ["PENDING", "PAID"]:
        records = records.filter(payment_status=payment_status)

    records = records.order_by("-entry_time")

    context = {
        "records": records,
        "query": query,
        "selected_status": status,
        "selected_payment": payment_status,
        "total_records": ParkingRecord.objects.count(),
        "active_records": ParkingRecord.objects.filter(status="ACTIVE").count(),
        "completed_records": ParkingRecord.objects.filter(status="COMPLETED").count(),
    }

    return render(request, "parking/parking_records.html", context)