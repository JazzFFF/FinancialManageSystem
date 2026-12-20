from decimal import Decimal
from django.db.models import Sum, Q
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

from apps.core.response_utils import success_response, error_response
from apps.accounts.models import Account, Transaction
from apps.accounts.services import get_account_balance


def _month_agg(user, year, month):
    from apps.accounts.models import Transaction as T
    start = timezone.datetime(year, month, 1).date()
    if month == 12:
        end = timezone.datetime(year + 1, 1, 1).date() - timezone.timedelta(days=1)
    else:
        end = timezone.datetime(year, month + 1, 1).date() - timezone.timedelta(days=1)
    qs = T.objects.filter(user=user, transaction_date__gte=start, transaction_date__lte=end)
    income = qs.filter(transaction_type=Transaction.TYPE_INCOME).aggregate(s=Sum("amount"))["s"] or Decimal("0")
    expense = qs.filter(transaction_type=Transaction.TYPE_EXPENSE).aggregate(s=Sum("amount"))["s"] or Decimal("0")
    return income, expense


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):
    """D-1 仪表盘：总资产、各账户余额、本月收支概览等。"""
    now = timezone.now()
    accounts = Account.objects.filter(user=request.user, is_active=True)
    total_balance = sum(get_account_balance(a) for a in accounts)
    month_income, month_expense = _month_agg(request.user, now.year, now.month)
    data = {
        "total_balance": str(total_balance),
        "accounts": [{"id": a.id, "name": a.name, "balance": str(get_account_balance(a))} for a in accounts],
        "month_income": str(month_income),
        "month_expense": str(month_expense),
        "month_surplus": str(month_income - month_expense),
    }
    return success_response(data=data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def monthly_summary(request):
    """R-1 月度收支汇总。"""
    year = int(request.GET.get("year", timezone.now().year))
    month = int(request.GET.get("month", timezone.now().month))
    if month < 1 or month > 12:
        return error_response("月份无效", "INVALID_MONTH", 400)
    income, expense = _month_agg(request.user, year, month)
    return success_response(data={"year": year, "month": month, "income": str(income), "expense": str(expense), "surplus": str(income - expense)})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def yearly_summary(request):
    """R-2 年度收支汇总。"""
    year = int(request.GET.get("year", timezone.now().year))
    from django.db.models import Sum
    qs = Transaction.objects.filter(user=request.user, transaction_date__year=year)
    income = qs.filter(transaction_type=Transaction.TYPE_INCOME).aggregate(s=Sum("amount"))["s"] or Decimal("0")
    expense = qs.filter(transaction_type=Transaction.TYPE_EXPENSE).aggregate(s=Sum("amount"))["s"] or Decimal("0")
    return success_response(data={"year": year, "income": str(income), "expense": str(expense), "surplus": str(income - expense)})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def category_breakdown(request):
    """R-3 分类占比。"""
    year = int(request.GET.get("year", timezone.now().year))
    month = int(request.GET.get("month")) if request.GET.get("month") else None
    kind = request.GET.get("kind", "expense")  # expense or income
    from apps.accounts.models import Category
    from django.db.models import Sum
    qs = Transaction.objects.filter(user=request.user, transaction_type=kind)
    if month:
        qs = qs.filter(transaction_date__year=year, transaction_date__month=month)
    else:
        qs = qs.filter(transaction_date__year=year)
    per_cat = qs.values("category_id").annotate(total=Sum("amount")).order_by("-total")
    total_sum = sum(x["total"] for x in per_cat)
    cat_ids = [x["category_id"] for x in per_cat if x["category_id"]]
    names = {}
    if cat_ids:
        for c in Category.objects.filter(user=request.user, pk__in=cat_ids).values("id", "name"):
            names[c["id"]] = c["name"]
    data = [
        {
            "category_id": x["category_id"],
            "name": names.get(x["category_id"], ""),
            "total": str(x["total"]),
            "pct": str(round(float(x["total"]) / total_sum * 100, 1) if total_sum else 0),
        }
        for x in per_cat
    ]
    return success_response(data={"list": data, "total": str(total_sum)})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def export_excel(request):
    """R-5 导出 Excel。"""
    try:
        import openpyxl
        from io import BytesIO
        year = int(request.GET.get("year", timezone.now().year))
        month = int(request.GET.get("month")) if request.GET.get("month") else None
        qs = Transaction.objects.filter(user=request.user).select_related("account", "category").order_by("-transaction_date")
        if month:
            qs = qs.filter(transaction_date__year=year, transaction_date__month=month)
        else:
            qs = qs.filter(transaction_date__year=year)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["日期", "账户", "分类", "类型", "金额", "备注"])
        for t in qs[:5000]:
            ws.append([str(t.transaction_date), t.account.name, t.category.name if t.category else "", t.get_transaction_type_display(), str(t.amount), t.note or ""])
        buf = BytesIO()
        wb.save(buf)
        buf.seek(0)
        resp = HttpResponse(buf.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        resp["Content-Disposition"] = f"attachment; filename=transactions_{year}{f'_{month}' if month else ''}.xlsx"
        return resp
    except Exception as e:
        return HttpResponse(str(e), status=500)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def export_pdf(request):
    """R-5 导出 PDF。"""
    try:
        from reportlab.pdfgen import canvas
        from io import BytesIO
        year = int(request.GET.get("year", timezone.now().year))
        qs = Transaction.objects.filter(user=request.user, transaction_date__year=year).select_related("account", "category").order_by("-transaction_date")[:500]
        buf = BytesIO()
        p = canvas.Canvas(buf)
        p.drawString(100, 800, f"Transactions {year}")
        y = 780
        for t in qs:
            p.drawString(100, y, f"{t.transaction_date} {t.account.name} {t.get_transaction_type_display()} {t.amount}")
            y -= 15
        p.save()
        buf.seek(0)
        resp = HttpResponse(buf.getvalue(), content_type="application/pdf")
        resp["Content-Disposition"] = f"attachment; filename=transactions_{year}.pdf"
        return resp
    except Exception as e:
        return HttpResponse(str(e), status=500)
