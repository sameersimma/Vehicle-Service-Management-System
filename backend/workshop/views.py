import json
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.db.models.functions import TruncDate, TruncMonth, TruncYear
from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from .demo_seed import seed_demo_data
from .models import Component, Issue, Vehicle


def api_root(_request):
    return JsonResponse(
        {
            "message": "Vehicle Service Management System API",
            "endpoints": [
                "/api/components/",
                "/api/vehicles/",
                "/api/issues/",
                "/api/vehicles/<id>/pay/",
                "/api/revenue/",
                "/api/seed-demo/",
            ],
        }
    )


def parse_json(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError as exc:
        raise ValidationError(f"Invalid JSON payload: {exc.msg}") from exc


def parse_decimal(value, field_name):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValidationError({field_name: "Enter a valid decimal value."}) from exc


def parse_int(value, field_name):
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError({field_name: "Enter a valid integer value."}) from exc


def serialize_component(component):
    return {
        "id": component.id,
        "name": component.name,
        "component_type": component.component_type,
        "component_type_label": component.get_component_type_display(),
        "unit_price": float(component.unit_price),
        "details": component.details,
        "created_at": component.created_at.isoformat(),
    }


def serialize_issue(issue):
    return {
        "id": issue.id,
        "vehicle_id": issue.vehicle_id,
        "component_id": issue.component_id,
        "component_name": issue.component.name if issue.component else "",
        "title": issue.title,
        "description": issue.description,
        "resolution_type": issue.resolution_type,
        "resolution_type_label": issue.get_resolution_type_display(),
        "quantity": issue.quantity,
        "labor_charge": float(issue.labor_charge),
        "total_amount": float(issue.total_amount),
        "created_at": issue.created_at.isoformat(),
    }


def serialize_vehicle(vehicle):
    issues = vehicle.issues.select_related("component").all()
    return {
        "id": vehicle.id,
        "registration_number": vehicle.registration_number,
        "owner_name": vehicle.owner_name,
        "model_name": vehicle.model_name,
        "issue_summary": vehicle.issue_summary,
        "status": vehicle.status,
        "status_label": vehicle.get_status_display(),
        "total_amount": float(vehicle.total_amount),
        "paid_at": vehicle.paid_at.isoformat() if vehicle.paid_at else None,
        "created_at": vehicle.created_at.isoformat(),
        "issues": [serialize_issue(issue) for issue in issues],
    }


def validation_error_response(exc):
    if hasattr(exc, "message_dict"):
        payload = exc.message_dict
    elif hasattr(exc, "messages"):
        payload = exc.messages
    else:
        payload = [str(exc)]
    return JsonResponse({"errors": payload}, status=400)


@csrf_exempt
def components_view(request):
    if request.method == "GET":
        components = [serialize_component(component) for component in Component.objects.all()]
        return JsonResponse({"components": components})

    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])

    try:
        payload = parse_json(request)
        component = Component(
            name=payload.get("name", ""),
            component_type=payload.get("component_type", ""),
            unit_price=parse_decimal(payload.get("unit_price", 0), "unit_price"),
            details=payload.get("details", ""),
        )
        component.full_clean()
        component.save()
        return JsonResponse({"component": serialize_component(component)}, status=201)
    except ValidationError as exc:
        return validation_error_response(exc)


@csrf_exempt
def vehicles_view(request):
    if request.method == "GET":
        vehicles = Vehicle.objects.prefetch_related("issues__component").all()
        return JsonResponse({"vehicles": [serialize_vehicle(vehicle) for vehicle in vehicles]})

    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])

    try:
        payload = parse_json(request)
        vehicle = Vehicle(
            registration_number=payload.get("registration_number", "").upper(),
            owner_name=payload.get("owner_name", ""),
            model_name=payload.get("model_name", ""),
            issue_summary=payload.get("issue_summary", ""),
        )
        vehicle.full_clean()
        vehicle.save()
        return JsonResponse({"vehicle": serialize_vehicle(vehicle)}, status=201)
    except ValidationError as exc:
        return validation_error_response(exc)


@csrf_exempt
def issues_view(request):
    if request.method == "GET":
        issues = Issue.objects.select_related("vehicle", "component").all()
        return JsonResponse({"issues": [serialize_issue(issue) for issue in issues]})

    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])

    try:
        payload = parse_json(request)
        vehicle = get_object_or_404(Vehicle, pk=payload.get("vehicle_id"))
        component = get_object_or_404(Component, pk=payload.get("component_id"))
        issue = Issue(
            vehicle=vehicle,
            component=component,
            title=payload.get("title", ""),
            description=payload.get("description", ""),
            resolution_type=payload.get("resolution_type", ""),
            quantity=parse_int(payload.get("quantity", 1), "quantity"),
            labor_charge=parse_decimal(payload.get("labor_charge", 0), "labor_charge"),
        )
        issue.full_clean()
        issue.save()
        vehicle.refresh_from_db()
        return JsonResponse(
            {"issue": serialize_issue(issue), "vehicle": serialize_vehicle(vehicle)},
            status=201,
        )
    except ValidationError as exc:
        return validation_error_response(exc)


@csrf_exempt
def vehicle_pay_view(request, vehicle_id):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    vehicle = get_object_or_404(Vehicle, pk=vehicle_id)
    vehicle.recalculate_total()
    vehicle.mark_paid()
    return JsonResponse({"vehicle": serialize_vehicle(vehicle)})


def revenue_view(_request):
    paid_vehicles = Vehicle.objects.filter(status=Vehicle.STATUS_PAID, paid_at__isnull=False)

    def build_series(trunc_expression, label_format):
        rows = (
            paid_vehicles.annotate(period=trunc_expression)
            .values("period")
            .annotate(revenue=Sum("total_amount"))
            .order_by("period")
        )
        return [
            {
                "label": row["period"].strftime(label_format),
                "revenue": float(row["revenue"] or 0),
            }
            for row in rows
        ]

    return JsonResponse(
        {
            "daily": build_series(TruncDate("paid_at"), "%d %b %Y"),
            "monthly": build_series(TruncMonth("paid_at"), "%b %Y"),
            "yearly": build_series(TruncYear("paid_at"), "%Y"),
            "total_revenue": float(
                paid_vehicles.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
            ),
        }
    )


@csrf_exempt
def seed_demo_view(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    result = seed_demo_data()
    status = 201 if result["created"] else 400
    return JsonResponse(result, status=status)
