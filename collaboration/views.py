from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from hr.models import Employee, Leave
from approval.models import ProcessInstance, ApprovalTask
from collaboration.models import Task, Message, WorkLog, WeeklyReport
from admin_office.models import Announcement
from documents.models import Document
from finance.models import Reimbursement, Contract


@login_required
def dashboard(request):
    user = request.user
    context = {
        "announcements": Announcement.objects.filter(status="published", is_pinned=True)[:5],
        "pending_approvals": ApprovalTask.objects.filter(assignee=user, status="pending").count(),
        "my_tasks_todo": Task.objects.filter(assignee=user, status="todo").count(),
        "my_tasks_progress": Task.objects.filter(assignee=user, status="in_progress").count(),
        "unread_messages": Message.objects.filter(receiver=user, is_read=False).count(),
        "pending_leaves": Leave.objects.filter(status="pending").count(),
        "pending_reimbursements": Reimbursement.objects.filter(status__in=["pending", "approving"]).count(),
        "recent_documents": Document.objects.all()[:5],
        "recent_tasks": Task.objects.filter(assignee=user)[:5],
        "recent_processes": ProcessInstance.objects.filter(applicant=user)[:5],
    }
    return render(request, "dashboard.html", context)
