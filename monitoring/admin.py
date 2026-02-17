from django.contrib import admin
from .models import MonitoringLog

@admin.register(MonitoringLog)
class MonitoringLogAdmin(admin.ModelAdmin):
    list_display = ('submission', 'event_type', 'confidence_score', 'timestamp')
    list_filter = ('event_type', 'timestamp')
    search_fields = ('submission__student__username', 'submission__exam__title')
