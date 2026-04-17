from django.urls import path

from . import views

urlpatterns = [
    path("", views.api_root, name="api-root"),
    path("components/", views.components_view, name="components"),
    path("vehicles/", views.vehicles_view, name="vehicles"),
    path("issues/", views.issues_view, name="issues"),
    path("vehicles/<int:vehicle_id>/pay/", views.vehicle_pay_view, name="vehicle-pay"),
    path("revenue/", views.revenue_view, name="revenue"),
    path("seed-demo/", views.seed_demo_view, name="seed-demo"),
]
