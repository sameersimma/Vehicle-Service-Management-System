import json
from decimal import Decimal

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Component, Issue, Vehicle


class WorkshopApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.component = Component.objects.create(
            name="Brake Pad",
            component_type=Component.TYPE_NEW,
            unit_price=Decimal("2500.00"),
        )

    def test_issue_updates_vehicle_total(self):
        vehicle = Vehicle.objects.create(
            registration_number="KA01AB1234",
            owner_name="Riya",
            model_name="Honda City",
            issue_summary="Brake noise",
        )

        Issue.objects.create(
            vehicle=vehicle,
            component=self.component,
            title="Front brake replacement",
            description="Replace worn pads",
            resolution_type=Component.TYPE_NEW,
            quantity=2,
            labor_charge=Decimal("300.00"),
        )

        vehicle.refresh_from_db()
        self.assertEqual(vehicle.total_amount, Decimal("5300.00"))

    def test_payment_endpoint_marks_vehicle_paid(self):
        vehicle = Vehicle.objects.create(
            registration_number="KA02CD5678",
            owner_name="Aman",
            model_name="Hyundai i20",
            issue_summary="General service",
        )
        Issue.objects.create(
            vehicle=vehicle,
            component=self.component,
            title="Service item",
            description="Standard replacement",
            resolution_type=Component.TYPE_NEW,
            quantity=1,
            labor_charge=Decimal("500.00"),
        )

        response = self.client.post(reverse("vehicle-pay", args=[vehicle.id]))
        self.assertEqual(response.status_code, 200)

        vehicle.refresh_from_db()
        self.assertEqual(vehicle.status, Vehicle.STATUS_PAID)
        self.assertIsNotNone(vehicle.paid_at)

    def test_revenue_endpoint_returns_paid_totals(self):
        Vehicle.objects.create(
            registration_number="KA03EF9012",
            owner_name="Noah",
            model_name="Tata Nexon",
            issue_summary="Wheel alignment",
            status=Vehicle.STATUS_PAID,
            total_amount=Decimal("1800.00"),
            paid_at=timezone.now(),
        )
        response = self.client.get(reverse("revenue"))
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["total_revenue"], 1800.0)
        self.assertTrue(payload["daily"])

    def test_component_creation_endpoint(self):
        response = self.client.post(
            reverse("components"),
            data=json.dumps(
                {
                    "name": "Engine Tuning",
                    "component_type": "repair",
                    "unit_price": "1200.00",
                    "details": "Repair service",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Component.objects.count(), 2)

    def test_seed_demo_endpoint_requires_empty_database(self):
        response = self.client.post(reverse("seed-demo"))
        self.assertEqual(response.status_code, 400)

    def test_seed_demo_endpoint_populates_empty_database(self):
        Issue.objects.all().delete()
        Vehicle.objects.all().delete()
        Component.objects.all().delete()

        response = self.client.post(reverse("seed-demo"))
        self.assertEqual(response.status_code, 201)
        payload = response.json()
        self.assertTrue(payload["created"])
        self.assertGreater(Component.objects.count(), 0)
        self.assertGreater(Vehicle.objects.count(), 0)
        self.assertGreater(Issue.objects.count(), 0)

