"""Admin registration for Doctor model."""

from django.contrib import admin

from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "specialization",
        "license_number",
        "email",
        "years_of_experience",
        "consultation_fee",
    )
    list_filter = ("specialization", "created_at")
    search_fields = ("name", "specialization", "license_number", "email")
