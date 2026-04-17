from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.utils import timezone


class Component(models.Model):
    TYPE_NEW = "new"
    TYPE_REPAIR = "repair"
    TYPE_CHOICES = [
        (TYPE_NEW, "New Component"),
        (TYPE_REPAIR, "Repair Service"),
    ]

    name = models.CharField(max_length=120)
    component_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_component_type_display()})"


class Vehicle(models.Model):
    STATUS_OPEN = "open"
    STATUS_PAID = "paid"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Open"),
        (STATUS_PAID, "Paid"),
    ]

    registration_number = models.CharField(max_length=40, unique=True)
    owner_name = models.CharField(max_length=120, blank=True)
    model_name = models.CharField(max_length=120)
    issue_summary = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "registration_number"]

    def __str__(self):
        return self.registration_number

    def recalculate_total(self, save=True):
        total = self.issues.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
        self.total_amount = total
        if save:
            self.save(update_fields=["total_amount", "updated_at"])
        return total

    def mark_paid(self):
        self.status = self.STATUS_PAID
        self.paid_at = timezone.now()
        self.save(update_fields=["status", "paid_at", "updated_at"])


class Issue(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="issues")
    component = models.ForeignKey(
        Component,
        on_delete=models.SET_NULL,
        related_name="issues",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=120)
    description = models.TextField()
    resolution_type = models.CharField(max_length=20, choices=Component.TYPE_CHOICES)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    labor_charge = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "title"]

    def __str__(self):
        return f"{self.vehicle.registration_number}: {self.title}"

    def clean(self):
        if not self.component:
            raise ValidationError({"component": "Select a component or repair service."})
        if self.component.component_type != self.resolution_type:
            raise ValidationError({"component": "Selected item must match the chosen resolution type."})

    def calculate_total(self):
        component_total = Decimal("0.00")
        if self.component_id:
            component_total = self.component.unit_price * self.quantity
        return component_total + self.labor_charge

    def save(self, *args, **kwargs):
        self.full_clean()
        self.total_amount = self.calculate_total()
        super().save(*args, **kwargs)
        self.vehicle.recalculate_total()

    def delete(self, *args, **kwargs):
        vehicle = self.vehicle
        super().delete(*args, **kwargs)
        vehicle.recalculate_total()
