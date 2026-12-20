import logging
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from apps.core.response_utils import success_response, error_response, pagination_response
from .models import Budget

logger = logging.getLogger(__name__)


def _budget_spent(user, year, month, category_id):
    from django.db.models import Sum
    from apps.accounts.models import Transaction
    qs = Transaction.objects.filter(user=user, transaction_date__year=year, transaction_date__month=month, transaction_type="expense")
    if category_id:
        qs = qs.filter(category_id=category_id)
    return qs.aggregate(s=Sum("amount"))["s"] or 0


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def budget_list(request):
    if request.method == "GET":
        qs = Budget.objects.filter(user=request.user).order_by("-year", "-month")
        total = qs.count()
        page = max(1, int(request.GET.get("page", 1)))
        page_size = min(100, max(1, int(request.GET.get("page_size", 20))))
        offset = (page - 1) * page_size
        items = qs[offset : offset + page_size]
        data_list = []
        for b in items:
            spent = _budget_spent(request.user, b.year, b.month, b.category_id)
            rate = (float(spent) / float(b.amount) * 100) if b.amount else 0
            data_list.append({
                "id": b.id, "year": b.year, "month": b.month, "amount": str(b.amount),
                "category_id": b.category_id, "alert_threshold": b.alert_threshold,
                "spent": str(spent), "execution_rate": round(rate, 1), "over_budget": rate > b.alert_threshold,
            })
        return pagination_response(data_list, total, page, page_size)
    # POST 创建
    try:
        from decimal import Decimal
        year = int(request.data.get("year", 0))
        month = int(request.data.get("month", 0))
        amount = Decimal(str(request.data.get("amount", 0)))
        category_id = request.data.get("category_id")
        alert_threshold = int(request.data.get("alert_threshold", 80))
        if not year or not month:
            return error_response("年份和月份不能为空", "INVALID_PARAMS", 400)
        if amount < 0:
            return error_response("预算金额不能为负", "INVALID_AMOUNT", 400)
        category = None
        if category_id:
            from apps.accounts.models import Category
            category = Category.objects.filter(user=request.user, pk=category_id).first()
        b = Budget.objects.create(
            user=request.user,
            year=year,
            month=month,
            amount=amount,
            category=category,
            alert_threshold=min(100, max(0, alert_threshold)),
        )
        return success_response(data={"id": b.id, "year": b.year, "month": b.month, "amount": str(b.amount)}, status_code=201)
    except Exception as e:
        logger.error("创建预算失败: %s", e, exc_info=True)
        return error_response("创建失败", "CREATE_ERROR", 500)


@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def budget_detail(request, pk):
    try:
        b = Budget.objects.get(pk=pk, user=request.user)
    except Budget.DoesNotExist:
        return error_response("预算不存在", "NOT_FOUND", 404)
    if request.method == "GET":
        return success_response(data={"id": b.id, "year": b.year, "month": b.month, "amount": str(b.amount), "category_id": b.category_id, "alert_threshold": b.alert_threshold})
    if request.method in ("PUT", "PATCH"):
        try:
            from decimal import Decimal
            if "year" in request.data:
                b.year = int(request.data["year"])
            if "month" in request.data:
                b.month = int(request.data["month"])
            if "amount" in request.data:
                b.amount = Decimal(str(request.data["amount"]))
            if "alert_threshold" in request.data:
                b.alert_threshold = min(100, max(0, int(request.data["alert_threshold"])))
            if "category_id" in request.data:
                cid = request.data["category_id"]
                if cid:
                    from apps.accounts.models import Category
                    cat = Category.objects.filter(user=request.user, pk=cid).first()
                    b.category = cat
                else:
                    b.category = None
            b.save()
            return success_response(data={"id": b.id}, message="更新成功")
        except Exception as e:
            logger.error("更新预算失败: %s", e, exc_info=True)
            return error_response("更新失败", "UPDATE_ERROR", 500)
    if request.method == "DELETE":
        b.delete()
        return success_response(message="已删除", status_code=204)
    return success_response(data={"id": b.id})
