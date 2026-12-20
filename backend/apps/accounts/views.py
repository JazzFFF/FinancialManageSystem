"""
账务 API：账户、分类、流水、转账、标签。阶段三将完善实现。
"""
import logging
from decimal import Decimal
from django.db import transaction as db_transaction
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt

from apps.core.response_utils import success_response, error_response, pagination_response
from apps.core.models import AuditLog
from apps.core.security_utils import sanitize_text_content, validate_file_extension, validate_file_size, MAX_UPLOAD_SIZE
from .models import Account, Category, Tag, Transaction, TransactionTag, Attachment

logger = logging.getLogger(__name__)


def _audit(user, action: str, params: dict | None = None):
    try:
        AuditLog.objects.create(user=user, action=action, params=params or {})
    except Exception as e:
        logger.warning("审计日志写入失败: %s", e)


# ---------- 账户 ----------
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def account_list(request):
    if request.method == "GET":
        try:
            qs = Account.objects.filter(user=request.user).order_by("-is_default", "created_at")
            if request.GET.get("active_only") == "1":
                qs = qs.filter(is_active=True)
            total = qs.count()
            page = max(1, int(request.GET.get("page", 1)))
            page_size = min(100, max(1, int(request.GET.get("page_size", 20))))
            offset = (page - 1) * page_size
            items = qs[offset : offset + page_size]
            from .services import get_account_balance
            data_list = [
                {
                    "id": a.id,
                    "name": a.name,
                    "account_type": a.account_type,
                    "initial_balance": str(a.initial_balance),
                    "balance": str(get_account_balance(a)),
                    "is_active": a.is_active,
                    "is_default": a.is_default,
                    "remark": a.remark or "",
                }
                for a in items
            ]
            return pagination_response(data_list, total, page, page_size)
        except Exception as e:
            logger.error("账户列表失败: %s", e, exc_info=True)
            return error_response("获取失败", "LIST_ERROR", 500)
    # POST 创建
    try:
        name = sanitize_text_content((request.data.get("name") or "").strip(), max_length=64)
        if not name:
            return error_response("账户名称不能为空", "INVALID_NAME", 400)
        account_type = request.data.get("account_type") or Account.TYPE_CASH
        if account_type not in dict(Account.TYPE_CHOICES):
            account_type = Account.TYPE_CASH
        initial_balance = Decimal(str(request.data.get("initial_balance", 0)))
        remark = sanitize_text_content(str(request.data.get("remark", "")), max_length=256)
        is_default = bool(request.data.get("is_default", False))
        if is_default:
            Account.objects.filter(user=request.user).update(is_default=False)
        acc = Account.objects.create(
            user=request.user,
            name=name,
            account_type=account_type,
            initial_balance=initial_balance,
            is_default=is_default,
            remark=remark,
        )
        _audit(request.user, "account_create", {"id": acc.id, "name": name})
        return success_response(data={"id": acc.id, "name": acc.name, "account_type": acc.account_type}, status_code=201)
    except Exception as e:
        logger.error("创建账户失败: %s", e, exc_info=True)
        return error_response("创建失败", "CREATE_ERROR", 500)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def account_detail(request, pk):
    try:
        acc = Account.objects.get(pk=pk, user=request.user)
    except Account.DoesNotExist:
        return error_response("账户不存在", "NOT_FOUND", 404)
    if request.method == "GET":
        from .services import get_account_balance
        return success_response(data={
            "id": acc.id,
            "name": acc.name,
            "account_type": acc.account_type,
            "initial_balance": str(acc.initial_balance),
            "balance": str(get_account_balance(acc)),
            "is_active": acc.is_active,
            "is_default": acc.is_default,
            "remark": acc.remark or "",
        })
    if request.method in ("PUT", "PATCH"):
        try:
            if "name" in request.data:
                acc.name = sanitize_text_content(str(request.data["name"]), max_length=64)
            if "account_type" in request.data and request.data["account_type"] in dict(Account.TYPE_CHOICES):
                acc.account_type = request.data["account_type"]
            if "remark" in request.data:
                acc.remark = sanitize_text_content(str(request.data["remark"]), max_length=256)
            if "is_active" in request.data:
                acc.is_active = bool(request.data["is_active"])
            if "is_default" in request.data and request.data["is_default"]:
                Account.objects.filter(user=request.user).update(is_default=False)
                acc.is_default = True
            acc.save()
            _audit(request.user, "account_update", {"id": acc.id})
            return success_response(data={"id": acc.id}, message="更新成功")
        except Exception as e:
            logger.error("更新账户失败: %s", e, exc_info=True)
            return error_response("更新失败", "UPDATE_ERROR", 500)
    if request.method == "DELETE":
        try:
            acc.delete()
            _audit(request.user, "account_delete", {"id": pk})
            return success_response(message="已删除", status_code=204)
        except Exception as e:
            logger.error("删除账户失败: %s", e, exc_info=True)
            return error_response("删除失败", "DELETE_ERROR", 500)
    return error_response("方法不允许", "METHOD_NOT_ALLOWED", 405)


# ---------- 分类 ----------
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def category_list(request):
    if request.method == "GET":
        try:
            qs = Category.objects.filter(user=request.user).order_by("category_type", "sort_order", "id")
            cat_type = request.GET.get("type")
            if cat_type in ("income", "expense"):
                qs = qs.filter(category_type=cat_type)
            total = qs.count()
            page = max(1, int(request.GET.get("page", 1)))
            page_size = min(100, max(1, int(request.GET.get("page_size", 50))))
            offset = (page - 1) * page_size
            items = qs[offset : offset + page_size]
            data_list = [
                {"id": c.id, "name": c.name, "category_type": c.category_type, "icon": c.icon or "", "color": c.color or "", "sort_order": c.sort_order}
                for c in items
            ]
            return pagination_response(data_list, total, page, page_size)
        except Exception as e:
            logger.error("分类列表失败: %s", e, exc_info=True)
            return error_response("获取失败", "LIST_ERROR", 500)
    try:
        name = sanitize_text_content((request.data.get("name") or "").strip(), max_length=64)
        if not name:
            return error_response("分类名称不能为空", "INVALID_NAME", 400)
        cat_type = request.data.get("category_type") or Category.TYPE_EXPENSE
        if cat_type not in dict(Category.TYPE_CHOICES):
            cat_type = Category.TYPE_EXPENSE
        icon = sanitize_text_content(str(request.data.get("icon", "")), max_length=32)
        color = sanitize_text_content(str(request.data.get("color", "")), max_length=16)
        sort_order = int(request.data.get("sort_order", 0))
        cat = Category.objects.create(
            user=request.user,
            name=name,
            category_type=cat_type,
            icon=icon,
            color=color,
            sort_order=sort_order,
        )
        return success_response(data={"id": cat.id, "name": cat.name, "category_type": cat.category_type}, status_code=201)
    except Exception as e:
        logger.error("创建分类失败: %s", e, exc_info=True)
        return error_response("创建失败", "CREATE_ERROR", 500)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def category_detail(request, pk):
    try:
        cat = Category.objects.get(pk=pk, user=request.user)
    except Category.DoesNotExist:
        return error_response("分类不存在", "NOT_FOUND", 404)
    if request.method == "GET":
        return success_response(data={
            "id": cat.id,
            "name": cat.name,
            "category_type": cat.category_type,
            "icon": cat.icon or "",
            "color": cat.color or "",
            "sort_order": cat.sort_order,
        })
    if request.method in ("PUT", "PATCH"):
        try:
            if "name" in request.data:
                cat.name = sanitize_text_content(str(request.data["name"]), max_length=64)
            if "icon" in request.data:
                cat.icon = sanitize_text_content(str(request.data["icon"]), max_length=32)
            if "color" in request.data:
                cat.color = sanitize_text_content(str(request.data["color"]), max_length=16)
            if "sort_order" in request.data:
                cat.sort_order = int(request.data["sort_order"])
            cat.save()
            return success_response(data={"id": cat.id}, message="更新成功")
        except Exception as e:
            logger.error("更新分类失败: %s", e, exc_info=True)
            return error_response("更新失败", "UPDATE_ERROR", 500)
    if request.method == "DELETE":
        if cat.transactions.exists():
            return error_response("该分类下存在流水，无法删除", "HAS_TRANSACTIONS", 400)
        cat.delete()
        _audit(request.user, "category_delete", {"id": pk})
        return success_response(message="已删除", status_code=204)
    return error_response("方法不允许", "METHOD_NOT_ALLOWED", 405)


# ---------- 标签 ----------
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def tag_list(request):
    if request.method == "GET":
        qs = Tag.objects.filter(user=request.user).order_by("name")
        data_list = [{"id": t.id, "name": t.name} for t in qs]
        return success_response(data={"list": data_list, "total": len(data_list)})
    name = sanitize_text_content((request.data.get("name") or "").strip(), max_length=32)
    if not name:
        return error_response("标签名称不能为空", "INVALID_NAME", 400)
    tag, created = Tag.objects.get_or_create(user=request.user, name=name)
    return success_response(data={"id": tag.id, "name": tag.name}, status_code=201 if created else 200)


# ---------- 流水 ----------
def _transaction_serialize(t: Transaction):
    tags = [{"id": tt.tag.id, "name": tt.tag.name} for tt in t.transactiontag_set.select_related("tag")]
    return {
        "id": t.id,
        "account_id": t.account_id,
        "account_name": t.account.name,
        "category_id": t.category_id,
        "category_name": t.category.name if t.category else "",
        "amount": str(t.amount),
        "transaction_date": t.transaction_date.isoformat(),
        "transaction_type": t.transaction_type,
        "note": t.note or "",
        "tags": tags,
        "transfer_id": t.transfer_id or "",
        "created_at": t.created_at.isoformat(),
    }


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def transaction_list(request):
    if request.method == "GET":
        try:
            qs = Transaction.objects.filter(user=request.user).select_related("account", "category").prefetch_related("transactiontag_set__tag")
            # 筛选
            if request.GET.get("account_id"):
                qs = qs.filter(account_id=request.GET.get("account_id"))
            if request.GET.get("category_id"):
                qs = qs.filter(category_id=request.GET.get("category_id"))
            if request.GET.get("date_from"):
                qs = qs.filter(transaction_date__gte=request.GET.get("date_from"))
            if request.GET.get("date_to"):
                qs = qs.filter(transaction_date__lte=request.GET.get("date_to"))
            if request.GET.get("keyword"):
                qs = qs.filter(note__icontains=request.GET.get("keyword"))
            order_by = request.GET.get("order_by", "-transaction_date")
            allowed_order = {"transaction_date", "-transaction_date", "amount", "-amount", "id", "-id"}
            if order_by in allowed_order:
                qs = qs.order_by(order_by)
            else:
                qs = qs.order_by("-transaction_date")
            total = qs.count()
            page = max(1, int(request.GET.get("page", 1)))
            page_size = min(100, max(1, int(request.GET.get("page_size", 20))))
            offset = (page - 1) * page_size
            items = qs[offset : offset + page_size]
            data_list = [_transaction_serialize(t) for t in items]
            return pagination_response(data_list, total, page, page_size)
        except Exception as e:
            logger.error("流水列表失败: %s", e, exc_info=True)
            return error_response("获取失败", "LIST_ERROR", 500)
    # POST 记一笔
    try:
        account_id = request.data.get("account_id")
        category_id = request.data.get("category_id")
        amount = request.data.get("amount")
        transaction_date = request.data.get("transaction_date") or timezone.now().date().isoformat()
        transaction_type = request.data.get("transaction_type") or Transaction.TYPE_EXPENSE
        note = sanitize_text_content(str(request.data.get("note", "")), max_length=500)
        if not account_id:
            return error_response("请选择账户", "MISSING_ACCOUNT", 400)
        if not amount:
            return error_response("金额不能为空", "MISSING_AMOUNT", 400)
        amount = Decimal(str(amount))
        if amount <= 0:
            return error_response("金额必须大于0", "INVALID_AMOUNT", 400)
        if transaction_type not in (Transaction.TYPE_INCOME, Transaction.TYPE_EXPENSE):
            return error_response("类型须为 income 或 expense", "INVALID_TYPE", 400)
        if not category_id and transaction_type in (Transaction.TYPE_INCOME, Transaction.TYPE_EXPENSE):
            return error_response("请选择分类", "MISSING_CATEGORY", 400)
        acc = Account.objects.filter(user=request.user, pk=account_id).first()
        if not acc:
            return error_response("账户不存在", "ACCOUNT_NOT_FOUND", 404)
        cat = None
        if category_id:
            cat = Category.objects.filter(user=request.user, pk=category_id).first()
            if not cat:
                return error_response("分类不存在", "CATEGORY_NOT_FOUND", 404)
        from .services import create_transaction
        t = create_transaction(
            user=request.user,
            account=acc,
            category=cat,
            amount=amount,
            transaction_date=transaction_date,
            transaction_type=transaction_type,
            note=note,
            tag_ids=request.data.get("tag_ids") or [],
        )
        _audit(request.user, "transaction_create", {"id": t.id})
        return success_response(data=_transaction_serialize(t), status_code=201)
    except Exception as e:
        logger.error("记一笔失败: %s", e, exc_info=True)
        return error_response(str(e) or "创建失败", "CREATE_ERROR", 500)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def transaction_detail(request, pk):
    try:
        t = Transaction.objects.select_related("account", "category").prefetch_related("transactiontag_set__tag", "attachments").get(pk=pk, user=request.user)
    except Transaction.DoesNotExist:
        return error_response("流水不存在", "NOT_FOUND", 404)
    if request.method == "GET":
        data = _transaction_serialize(t)
        data["attachments"] = [{"id": a.id, "name": a.name or a.file.name, "url": a.file.url if a.file else ""} for a in t.attachments.all()]
        return success_response(data=data)
    if request.method in ("PUT", "PATCH"):
        try:
            from .services import update_transaction
            update_transaction(t, request.data, request.user)
            t.refresh_from_db()
            t = Transaction.objects.select_related("account", "category").prefetch_related("transactiontag_set__tag").get(pk=pk)
            _audit(request.user, "transaction_update", {"id": pk})
            return success_response(data=_transaction_serialize(t), message="更新成功")
        except ValueError as e:
            return error_response(str(e), "VALIDATION_ERROR", 400)
        except Exception as e:
            logger.error("更新流水失败: %s", e, exc_info=True)
            return error_response("更新失败", "UPDATE_ERROR", 500)
    if request.method == "DELETE":
        try:
            from .services import delete_transaction
            delete_transaction(t, request.user)
            _audit(request.user, "transaction_delete", {"id": pk})
            return success_response(message="已删除", status_code=204)
        except Exception as e:
            logger.error("删除流水失败: %s", e, exc_info=True)
            return error_response("删除失败", "DELETE_ERROR", 500)
    return error_response("方法不允许", "METHOD_NOT_ALLOWED", 405)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def transaction_attachments(request, pk):
    """T-5 流水附件：列表与上传（图片/PDF，≤5MB）。"""
    try:
        t = Transaction.objects.get(pk=pk, user=request.user)
    except Transaction.DoesNotExist:
        return error_response("流水不存在", "NOT_FOUND", 404)
    if request.method == "GET":
        items = t.attachments.all()
        data_list = [{"id": a.id, "name": a.name or (a.file.name if a.file else ""), "url": a.file.url if a.file else ""} for a in items]
        return success_response(data={"list": data_list, "total": len(data_list)})
    # POST 上传
    f = request.FILES.get("file")
    if not f:
        return error_response("请选择文件", "MISSING_FILE", 400)
    if not validate_file_extension(f.name):
        return error_response("仅支持图片或 PDF", "INVALID_FILE_TYPE", 400)
    if not validate_file_size(f.size):
        return error_response(f"文件大小不超过 {MAX_UPLOAD_SIZE // (1024*1024)}MB", "FILE_TOO_LARGE", 400)
    att = Attachment.objects.create(transaction=t, file=f, name=f.name)
    return success_response(data={"id": att.id, "name": att.name, "url": att.file.url if att.file else ""}, status_code=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def transfer(request):
    """A-5 账户间转账：双笔流水，事务一致。"""
    try:
        from_account_id = request.data.get("from_account_id")
        to_account_id = request.data.get("to_account_id")
        amount = request.data.get("amount")
        note = sanitize_text_content(str(request.data.get("note", "")), max_length=500)
        if not from_account_id or not to_account_id:
            return error_response("请选择转出账户和转入账户", "MISSING_ACCOUNT", 400)
        if from_account_id == to_account_id:
            return error_response("转出与转入账户不能相同", "SAME_ACCOUNT", 400)
        if not amount:
            return error_response("金额不能为空", "MISSING_AMOUNT", 400)
        amount = Decimal(str(amount))
        if amount <= 0:
            return error_response("金额必须大于0", "INVALID_AMOUNT", 400)
        from_acc = Account.objects.filter(user=request.user, pk=from_account_id).first()
        to_acc = Account.objects.filter(user=request.user, pk=to_account_id).first()
        if not from_acc or not to_acc:
            return error_response("账户不存在", "ACCOUNT_NOT_FOUND", 404)
        from .services import do_transfer
        do_transfer(request.user, from_acc, to_acc, amount, note)
        _audit(request.user, "transfer", {"from": from_account_id, "to": to_account_id, "amount": str(amount)})
        return success_response(message="转账成功", status_code=201)
    except ValueError as e:
        return error_response(str(e), "VALIDATION_ERROR", 400)
    except Exception as e:
        logger.error("转账失败: %s", e, exc_info=True)
        return error_response("转账失败", "TRANSFER_ERROR", 500)
