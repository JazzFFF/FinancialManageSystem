from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "action", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("action",)
    readonly_fields = ("user", "action", "params", "created_at")
