"""
核心模型 - 审计日志等。
"""
from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    """审计日志：关键操作留痕（S-1）。"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=64)
    params = models.JSONField(default=dict, blank=True)  # 简要参数，不含敏感信息
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "core_auditlog"
        ordering = ["-created_at"]
