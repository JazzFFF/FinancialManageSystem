from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from apps.core.response_utils import success_response, error_response, pagination_response
from apps.core.security_utils import validate_file_extension, validate_file_size, MAX_UPLOAD_SIZE
from .models import Invoice


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def invoice_list(request):
    if request.method == "POST":
        f = request.FILES.get("file")
        if not f:
            return error_response("请选择文件", "MISSING_FILE", 400)
        if not validate_file_extension(f.name):
            return error_response("仅支持图片或 PDF", "INVALID_FILE_TYPE", 400)
        if not validate_file_size(f.size):
            return error_response(f"文件不超过 {MAX_UPLOAD_SIZE // (1024*1024)}MB", "FILE_TOO_LARGE", 400)
        transaction_id = request.data.get("transaction_id") or request.POST.get("transaction_id")
        inv = Invoice.objects.create(user=request.user, file=f, name=f.name)
        if transaction_id:
            from apps.accounts.models import Transaction
            if Transaction.objects.filter(pk=transaction_id, user=request.user).exists():
                inv.transaction_id = transaction_id
                inv.save()
        return success_response(data={"id": inv.id, "name": inv.name, "transaction_id": inv.transaction_id}, status_code=201)
    qs = Invoice.objects.filter(user=request.user).order_by("-created_at")
    total = qs.count()
    page = max(1, int(request.GET.get("page", 1)))
    page_size = min(100, max(1, int(request.GET.get("page_size", 20))))
    offset = (page - 1) * page_size
    items = qs[offset : offset + page_size]
    data_list = [{"id": i.id, "name": i.name or (i.file.name if i.file else ""), "transaction_id": i.transaction_id, "created_at": i.created_at.isoformat(), "file_url": i.file.url if i.file else None} for i in items]
    return pagination_response(data_list, total, page, page_size)


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def invoice_detail(request, pk):
    try:
        i = Invoice.objects.get(pk=pk, user=request.user)
    except Invoice.DoesNotExist:
        return error_response("发票不存在", "NOT_FOUND", 404)
    if request.method in ("PUT", "PATCH") and "transaction_id" in request.data:
        from apps.accounts.models import Transaction
        tid = request.data.get("transaction_id")
        if tid is None or Transaction.objects.filter(pk=tid, user=request.user).exists():
            i.transaction_id = tid
            i.save()
    return success_response(data={"id": i.id, "name": i.name or i.file.name, "transaction_id": i.transaction_id, "file_url": i.file.url if i.file else None})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def invoice_ocr_placeholder(request):
    """I-4 OCR 接口预留：返回 mock 或待对接."""
    return success_response(data={"message": "OCR 接口已预留，待对接识别服务"})
