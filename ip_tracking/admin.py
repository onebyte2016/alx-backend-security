from django.contrib import admin
from .models import RequestLog
from .models import SuspiciousIP


@admin.register(RequestLog)
class RequestLogAdmin(admin.ModelAdmin):
    list_display = ("ip_address", "path", "timestamp")
    list_filter = ("ip_address", "timestamp")
    search_fields = ("ip_address", "path")
    ordering = ("-timestamp",)




@admin.register(SuspiciousIP)
class SuspiciousIPAdmin(admin.ModelAdmin):
    list_display = ("ip_address", "reason", "flagged_at")
    list_filter = ("flagged_at",)
    search_fields = ("ip_address", "reason")
    ordering = ("-flagged_at",)
