from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .models import Component, Issue, Vehicle

COMPONENTS = [
    ("Battery Health Check", "repair", "899.00", "Diagnostic inspection for battery performance"),
    ("Motor Controller Service", "repair", "2200.00", "Controller tuning and calibration"),
    ("Brake Pad Set", "new", "1450.00", "Front and rear brake pad replacement"),
    ("Tyre Replacement", "new", "2800.00", "EV fleet tyre replacement"),
    ("Suspension Repair", "repair", "3100.00", "Shock absorber and suspension work"),
    ("Wiring Harness", "new", "1850.00", "Electrical harness replacement"),
    ("Charging Port Repair", "repair", "1650.00", "Port cleaning and connector repair"),
    ("DC Converter", "new", "4200.00", "Converter replacement unit"),
]

JOBS = [
    ("FYNEV101", "Fyn Partner A", "Hero Eddy", "Battery drain during delivery shift", 170, True, [
        ("Battery diagnostic", "Cell health and discharge test", "repair", "Battery Health Check", 1, "350.00"),
        ("Charging port cleanup", "Socket pin repair and cleanup", "repair", "Charging Port Repair", 1, "200.00"),
    ]),
    ("FYNEV102", "Fyn Partner B", "Omega Seiki Rage+", "Brake noise and low stopping power", 148, True, [
        ("Brake replacement", "Replace worn brake pads", "new", "Brake Pad Set", 1, "450.00"),
    ]),
    ("FYNEV103", "Fyn Hub North", "Piaggio Ape E-City", "Motor response delayed at low speed", 126, True, [
        ("Controller service", "Tune and calibrate controller", "repair", "Motor Controller Service", 1, "550.00"),
    ]),
    ("FYNEV104", "Fyn Hub South", "Mahindra Treo", "Front tyre wear and steering vibration", 112, True, [
        ("Tyre swap", "Replace both front tyres", "new", "Tyre Replacement", 2, "500.00"),
    ]),
    ("FYNEV105", "Fyn Partner C", "Hero NYX", "Charging interruption reported", 95, True, [
        ("Port repair", "Repair charger socket and latch", "repair", "Charging Port Repair", 1, "250.00"),
        ("Wiring replacement", "Replace damaged wiring section", "new", "Wiring Harness", 1, "300.00"),
    ]),
    ("FYNEV106", "Fyn Hub East", "Kinetic Safar Smart", "Suspension noise on rough roads", 81, True, [
        ("Suspension work", "Front suspension service", "repair", "Suspension Repair", 1, "650.00"),
    ]),
    ("FYNEV107", "Fyn Hub West", "Euler HiLoad EV", "Converter overheating alert", 67, True, [
        ("Converter replacement", "Replace DC converter unit", "new", "DC Converter", 1, "700.00"),
        ("Battery diagnostic", "Post replacement system check", "repair", "Battery Health Check", 1, "300.00"),
    ]),
    ("FYNEV108", "Fyn Partner D", "Hero Eddy", "Tyre and brake wear after heavy route", 53, True, [
        ("Tyre replacement", "Single rear tyre replacement", "new", "Tyre Replacement", 1, "300.00"),
        ("Brake replacement", "Brake pad change", "new", "Brake Pad Set", 1, "350.00"),
    ]),
    ("FYNEV109", "Fyn Partner E", "Mahindra Treo", "Intermittent charging socket issue", 39, True, [
        ("Port repair", "Repair charging contact point", "repair", "Charging Port Repair", 1, "200.00"),
    ]),
    ("FYNEV110", "Fyn Hub Central", "Omega Seiki Rage+", "Routine service and battery check", 24, True, [
        ("Battery diagnostic", "Routine battery health scan", "repair", "Battery Health Check", 1, "250.00"),
        ("Controller service", "Minor controller tune", "repair", "Motor Controller Service", 1, "300.00"),
    ]),
    ("FYNEV111", "Fyn Partner F", "Piaggio Ape E-City", "Open job for brake and suspension inspection", 8, False, [
        ("Controller inspection", "Workshop diagnosis before approval", "repair", "Motor Controller Service", 1, "400.00"),
        ("Suspension repair", "Pending repair work", "repair", "Suspension Repair", 1, "500.00"),
    ]),
    ("FYNEV112", "Fyn Hub North", "Hero NYX", "Open electrical repair ticket", 3, False, [
        ("Harness replacement", "Replace damaged harness", "new", "Wiring Harness", 1, "350.00"),
    ]),
]


@transaction.atomic
def seed_demo_data():
    if Component.objects.exists() or Vehicle.objects.exists() or Issue.objects.exists():
        return {"created": False, "message": "Seed data can only be added to an empty database."}

    component_map = {}
    for name, component_type, price, details in COMPONENTS:
        component = Component.objects.create(
            name=name,
            component_type=component_type,
            unit_price=Decimal(price),
            details=details,
        )
        component_map[name] = component

    now = timezone.now()
    for registration_number, owner_name, model_name, issue_summary, days_ago, is_paid, issues in JOBS:
        base_time = now - timedelta(days=days_ago)
        vehicle = Vehicle.objects.create(
            registration_number=registration_number,
            owner_name=owner_name,
            model_name=model_name,
            issue_summary=issue_summary,
        )
        Vehicle.objects.filter(pk=vehicle.pk).update(created_at=base_time, updated_at=base_time)
        vehicle.refresh_from_db()

        for index, (title, description, resolution_type, component_name, quantity, labor_charge) in enumerate(issues):
            issue = Issue.objects.create(
                vehicle=vehicle,
                component=component_map[component_name],
                title=title,
                description=description,
                resolution_type=resolution_type,
                quantity=quantity,
                labor_charge=Decimal(labor_charge),
            )
            Issue.objects.filter(pk=issue.pk).update(created_at=base_time + timedelta(hours=2 + index))

        vehicle.refresh_from_db()
        if is_paid:
            paid_at = base_time + timedelta(days=1, hours=4)
            Vehicle.objects.filter(pk=vehicle.pk).update(
                status=Vehicle.STATUS_PAID,
                paid_at=paid_at,
                updated_at=paid_at,
            )
        else:
            Vehicle.objects.filter(pk=vehicle.pk).update(updated_at=base_time + timedelta(hours=6))

    return {
        "created": True,
        "message": "Demo data added successfully.",
        "components": Component.objects.count(),
        "vehicles": Vehicle.objects.count(),
        "issues": Issue.objects.count(),
    }
