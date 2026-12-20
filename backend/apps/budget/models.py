from django.conf import settings
from django.db import models


class Budget(models.Model):
    """预算：按月/按分类，金额与预警阈值。"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets")
    year = models.PositiveSmallIntegerField()
    month = models.PositiveSmallIntegerField()
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    category = models.ForeignKey(
        "accounts.Category",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="budgets",
    )  # 空=总预算
    alert_threshold = models.PositiveSmallIntegerField(default=80)  # 执行率超过此值预警
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "budget_budget"
        unique_together = [["user", "year", "month", "category"]]
        ordering = ["-year", "-month"]
