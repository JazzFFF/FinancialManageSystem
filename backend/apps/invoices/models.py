from django.conf import settings
from django.db import models


class Invoice(models.Model):
    """发票：上传文件，可关联一笔流水。"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="invoices")
    file = models.FileField(upload_to="invoices/%Y/%m/")
    name = models.CharField(max_length=255, blank=True)
    transaction = models.ForeignKey(
        "accounts.Transaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invoices",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "invoices_invoice"
        ordering = ["-created_at"]
