"""Admin registration for PatientDoctorMapping model."""

from django.contrib import admin

from .models import PatientDoctorMapping


@admin.register(PatientDoctorMapping)
class PatientDoctorMappingAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "doctor", "assigned_by", "created_at")
    list_filter = ("created_at",)
    search_fields = ("patient__name", "doctor__name", "doctor__specialization")
