from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Sum, Avg


@require_GET
@staff_member_required
def hr_stats(request):
    from hr.models import Employee, Attendance, Leave, Overtime, Performance, Training, Salary
    from django.db.models import Q
    from datetime import date

    today = date.today()
    return JsonResponse({
        "employees": {
            "total": Employee.objects.count(),
            "regular": Employee.objects.filter(status="regular").count(),
            "probation": Employee.objects.filter(status="probation").count(),
            "resigned": Employee.objects.filter(status="resigned").count(),
        },
        "contracts_expiring": Employee.objects.filter(contract_end__isnull=False, contract_end__gte=today, contract_end__lte=date(today.year + 1, 1, 1)).count(),
        "attendance_today": Attendance.objects.filter(date=today).count(),
        "leaves_pending": Leave.objects.filter(status="pending").count(),
        "overtime_pending": Overtime.objects.filter(status="pending").count(),
        "trainings_active": Training.objects.filter(status="ongoing").count(),
        "salary_last_month": Salary.objects.order_by("-year", "-month").first().net_salary if Salary.objects.exists() else 0,
        "avg_performance": Performance.objects.aggregate(avg=Avg("score"))["avg"] or 0,
    })
