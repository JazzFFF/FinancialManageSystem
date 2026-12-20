from django.conf import settings
from django.db import models


class Notification(models.Model):
    """站内消息。"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=128)
    content = models.TextField(blank=True)
    notification_type = models.CharField(max_length=32, default="system")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications_notification"
        ordering = ["-created_at"]


class Announcement(models.Model):
    """系统公告。"""
    title = models.CharField(max_length=128)
    content = models.TextField(blank=True)
    effective_from = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications_announcement"
        ordering = ["-created_at"]
