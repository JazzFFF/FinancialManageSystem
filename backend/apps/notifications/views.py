from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from apps.core.response_utils import success_response, pagination_response
from .models import Notification


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def notification_list(request):
    qs = Notification.objects.filter(user=request.user).order_by("-created_at")
    total = qs.count()
    page = max(1, int(request.GET.get("page", 1)))
    page_size = min(100, max(1, int(request.GET.get("page_size", 20))))
    offset = (page - 1) * page_size
    items = qs[offset : offset + page_size]
    data_list = [{"id": n.id, "title": n.title, "content": n.content, "is_read": n.is_read, "created_at": n.created_at.isoformat()} for n in items]
    return pagination_response(data_list, total, page, page_size)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
def notification_read(request, pk):
    try:
        n = Notification.objects.get(pk=pk, user=request.user)
        n.is_read = True
        n.save()
        return success_response(message="已标记已读")
    except Notification.DoesNotExist:
        return success_response(message="不存在", status_code=404)
