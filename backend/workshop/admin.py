from django.contrib import admin

from .models import Component, Issue, Vehicle


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = ("name", "component_type", "unit_price", "created_at")
    list_filter = ("component_type",)
    search_fields = ("name", "details")


class IssueInline(admin.TabularInline):
    model = Issue
    extra = 0


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("registration_number", "model_name", "status", "total_amount", "paid_at")
    list_filter = ("status",)
    search_fields = ("registration_number", "owner_name", "model_name")
    inlines = [IssueInline]


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ("title", "vehicle", "resolution_type", "quantity", "total_amount")
    list_filter = ("resolution_type",)
    search_fields = ("title", "description", "vehicle__registration_number")
