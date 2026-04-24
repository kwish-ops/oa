from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.contrib.admin.views.decorators import staff_member_required


@require_GET
@staff_member_required
def dashboard_stats(request):
    from hr.models import Employee
    from approval.models import ProcessInstance, ApprovalTask
    from collaboration.models import Task, Message
    from documents.models import Document
    from finance.models import Reimbursement, Contract
    from admin_office.models import Announcement, Meeting
    from django.db.models import Sum

    user = request.user
    return JsonResponse({
        "employees": {
            "total": Employee.objects.count(),
            "active": Employee.objects.filter(status="regular").count(),
            "probation": Employee.objects.filter(status="probation").count(),
        },
        "approval": {
            "pending": ProcessInstance.objects.filter(status__in=["pending", "approving"]).count(),
            "approved": ProcessInstance.objects.filter(status="approved").count(),
            "my_pending_tasks": ApprovalTask.objects.filter(assignee=user, status="pending").count(),
        },
        "tasks": {
            "todo": Task.objects.filter(assignee=user, status="todo").count(),
            "in_progress": Task.objects.filter(assignee=user, status="in_progress").count(),
            "completed": Task.objects.filter(assignee=user, status="completed").count(),
        },
        "messages": {
            "unread": Message.objects.filter(receiver=user, is_read=False).count(),
        },
        "documents": Document.objects.count(),
        "announcements": Announcement.objects.filter(status="published").count(),
        "meetings_today": Meeting.objects.filter(start_time__date__gte=request.GET.get("date", "")).count() if request.GET.get("date") else 0,
        "reimbursement": {
            "pending": Reimbursement.objects.filter(status__in=["pending", "approving"]).count(),
            "total_paid": float(Reimbursement.objects.filter(status="paid").aggregate(total=Sum("amount"))["total"] or 0),
        },
        "contracts": {
            "active": Contract.objects.filter(status="active").count(),
            "total_amount": float(Contract.objects.filter(status="active").aggregate(total=Sum("amount"))["total"] or 0),
        },
    })
