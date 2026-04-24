from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Avg
import json


@require_GET
@staff_member_required
def process_stats(request):
    from approval.models import ProcessInstance, ProcessTemplate, ApprovalTask
    from django.db.models import Sum
    from datetime import timedelta
    from django.utils import timezone

    days = int(request.GET.get("days", 30))
    cutoff = timezone.now() - timedelta(days=days)

    instances = ProcessInstance.objects.filter(created_at__gte=cutoff)
    tasks = ApprovalTask.objects.filter(created_at__gte=cutoff)

    by_type = instances.values("template__name").annotate(count=Count("id"), approved=Count("id", filter__status="approved"))
    by_status = instances.values("status").annotate(count=Count("id"))

    return JsonResponse({
        "period_days": days,
        "total_instances": instances.count(),
        "approved": instances.filter(status="approved").count(),
        "rejected": instances.filter(status="rejected").count(),
        "pending": instances.filter(status__in=["pending", "approving"]).count(),
        "by_type": list(by_type),
        "by_status": list(by_status),
        "avg_duration_h": instances.filter(status="approved").aggregate(avg=Avg("duration_hours"))["avg"] or 0,
        "my_tasks": {
            "pending": tasks.filter(assignee=request.user, status="pending").count(),
            "completed": tasks.filter(assignee=request.user, status="approved").count(),
        },
    })
