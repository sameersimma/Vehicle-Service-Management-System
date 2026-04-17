from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from workshop.models import Component, Issue, Vehicle

components = [
    ("Battery Health Check", "repair", "899.00", "Diagnostic inspection for battery performance"),
    ("Motor Controller Service", "repair", "2200.00", "Controller tuning and calibration"),
    ("Brake Pad Set", "new", "1450.00", "Front and rear brake pad replacement"),
    ("Tyre Replacement", "new", "2800.00", "EV fleet tyre replacement"),
    ("Suspension Repair", "repair", "3100.00", "Shock absorber and suspension work"),
    ("Wiring Harness", "new", "1850.00", "Electrical harness replacement"),
    ("Charging Port Repair", "repair", "1650.00", "Port cleaning and connector repair"),
    ("DC Converter", "new", "4200.00", "Converter replacement unit"),
]

for name, component_type, price, details in components:
    Component.objects.get_or_create(
        name=name,
        defaults={
            "component_type": component_type,
            "unit_price": Decimal(price),
            "details": details,
        },
    )

component_map = {component.name: component for component in Component.objects.all()}

jobs = {
    "FYNEV101": (170, True, [
        ("Battery diagnostic", "Cell health and discharge test", "repair", "Battery Health Check", 1, "350.00"),
        ("Charging port cleanup", "Socket pin repair and cleanup", "repair", "Charging Port Repair", 1, "200.00"),
    ]),
    "FYNEV102": (148, True, [
        ("Brake replacement", "Replace worn brake pads", "new", "Brake Pad Set", 1, "450.00"),
    ]),
    "FYNEV103": (126, True, [
        ("Controller service", "Tune and calibrate controller", "repair", "Motor Controller Service", 1, "550.00"),
    ]),
    "FYNEV104": (112, True, [
        ("Tyre swap", "Replace both front tyres", "new", "Tyre Replacement", 2, "500.00"),
    ]),
    "FYNEV105": (95, True, [
        ("Port repair", "Repair charger socket and latch", "repair", "Charging Port Repair", 1, "250.00"),
        ("Wiring replacement", "Replace damaged wiring section", "new", "Wiring Harness", 1, "300.00"),
    ]),
    "FYNEV106": (81, True, [
        ("Suspension work", "Front suspension service", "repair", "Suspension Repair", 1, "650.00"),
    ]),
    "FYNEV107": (67, True, [
        ("Converter replacement", "Replace DC converter unit", "new", "DC Converter", 1, "700.00"),
        ("Battery diagnostic", "Post replacement system check", "repair", "Battery Health Check", 1, "300.00"),
    ]),
    "FYNEV108": (53, True, [
        ("Tyre replacement", "Single rear tyre replacement", "new", "Tyre Replacement", 1, "300.00"),
        ("Brake replacement", "Brake pad change", "new", "Brake Pad Set", 1, "350.00"),
    ]),
    "FYNEV109": (39, True, [
        ("Port repair", "Repair charging contact point", "repair", "Charging Port Repair", 1, "200.00"),
    ]),
    "FYNEV110": (24, True, [
        ("Battery diagnostic", "Routine battery health scan", "repair", "Battery Health Check", 1, "250.00"),
        ("Controller service", "Minor controller tune", "repair", "Motor Controller Service", 1, "300.00"),
    ]),
    "FYNEV111": (8, False, [
        ("Controller inspection", "Workshop diagnosis before approval", "repair", "Motor Controller Service", 1, "400.00"),
        ("Suspension repair", "Pending repair work", "repair", "Suspension Repair", 1, "500.00"),
    ]),
    "FYNEV112": (3, False, [
        ("Harness replacement", "Replace damaged harness", "new", "Wiring Harness", 1, "350.00"),
    ]),
}

now = timezone.now()
created_issues = 0

for registration_number, (days_ago, is_paid, issue_rows) in jobs.items():
    vehicle = Vehicle.objects.get(registration_number=registration_number)
    base_time = now - timedelta(days=days_ago)

    if not vehicle.issues.exists():
        for index, (title, description, resolution_type, component_name, quantity, labor_charge) in enumerate(issue_rows):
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
            created_issues += 1

    vehicle.refresh_from_db()
    if is_paid:
        paid_at = base_time + timedelta(days=1, hours=4)
        Vehicle.objects.filter(pk=vehicle.pk).update(
            status=Vehicle.STATUS_PAID,
            paid_at=paid_at,
            updated_at=paid_at,
        )
    else:
        Vehicle.objects.filter(pk=vehicle.pk).update(
            status=Vehicle.STATUS_OPEN,
            paid_at=None,
            updated_at=base_time + timedelta(hours=6),
        )

print({
    "created_issues": created_issues,
    "vehicles": Vehicle.objects.count(),
    "issues": Issue.objects.count(),
    "paid_vehicles": Vehicle.objects.filter(status=Vehicle.STATUS_PAID).count(),
})
