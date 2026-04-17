from decimal import Decimal

from django.utils import timezone

from .models import Component, Issue, Vehicle


def run():
    if Vehicle.objects.exists() or Component.objects.exists():
        return "Seed skipped: existing data found."

    battery = Component.objects.create(
        name="Battery Health Check",
        component_type=Component.TYPE_REPAIR,
        unit_price=Decimal("1200.00"),
        details="Diagnostic and battery performance inspection",
    )
    brake_pad = Component.objects.create(
        name="Brake Pad Set",
        component_type=Component.TYPE_NEW,
        unit_price=Decimal("1800.00"),
        details="Front wheel brake pad replacement set",
    )
    tire_service = Component.objects.create(
        name="Tyre Alignment",
        component_type=Component.TYPE_REPAIR,
        unit_price=Decimal("900.00"),
        details="Alignment and balancing for city fleet vehicles",
    )
    controller = Component.objects.create(
        name="Motor Controller",
        component_type=Component.TYPE_NEW,
        unit_price=Decimal("6500.00"),
        details="Replacement controller for electric delivery scooters",
    )

    vehicle_one = Vehicle.objects.create(
        registration_number="TN01EV1001",
        owner_name="Fyn Partner Fleet",
        model_name="Euler HiLoad EV",
        issue_summary="Battery drain reported during last-mile delivery route",
    )
    Issue.objects.create(
        vehicle=vehicle_one,
        component=battery,
        title="Battery inspection",
        description="Check battery health and charging stability",
        resolution_type=Component.TYPE_REPAIR,
        quantity=1,
        labor_charge=Decimal("300.00"),
    )
    vehicle_one.refresh_from_db()
    vehicle_one.mark_paid()
    Vehicle.objects.filter(pk=vehicle_one.pk).update(
        paid_at=timezone.now() - timezone.timedelta(days=1)
    )

    vehicle_two = Vehicle.objects.create(
        registration_number="TN01EV1002",
        owner_name="Fyn Direct Ops",
        model_name="Mahindra Treo Zor",
        issue_summary="Brake noise and reduced stopping response",
    )
    Issue.objects.create(
        vehicle=vehicle_two,
        component=brake_pad,
        title="Brake pad replacement",
        description="Replace worn front brake pads",
        resolution_type=Component.TYPE_NEW,
        quantity=1,
        labor_charge=Decimal("450.00"),
    )
    vehicle_two.refresh_from_db()
    vehicle_two.mark_paid()
    Vehicle.objects.filter(pk=vehicle_two.pk).update(
        paid_at=timezone.now() - timezone.timedelta(days=20)
    )

    vehicle_three = Vehicle.objects.create(
        registration_number="TN01EV1003",
        owner_name="Warehouse Shuttle",
        model_name="Altigreen neEV",
        issue_summary="Uneven tyre wear noticed during inspection",
    )
    Issue.objects.create(
        vehicle=vehicle_three,
        component=tire_service,
        title="Wheel alignment",
        description="Align wheels and balance front axle",
        resolution_type=Component.TYPE_REPAIR,
        quantity=1,
        labor_charge=Decimal("250.00"),
    )

    vehicle_four = Vehicle.objects.create(
        registration_number="TN01EV1004",
        owner_name="Fyn Partner Fleet",
        model_name="Omega Seiki Rage+",
        issue_summary="Controller fault and intermittent acceleration lag",
    )
    Issue.objects.create(
        vehicle=vehicle_four,
        component=controller,
        title="Controller replacement",
        description="Replace faulty motor controller and validate response",
        resolution_type=Component.TYPE_NEW,
        quantity=1,
        labor_charge=Decimal("700.00"),
    )

    return "Seed completed successfully."
