from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth


@require_GET
@staff_member_required
def finance_stats(request):
    from finance.models import Reimbursement, Contract, Budget, Invoice, Loan
    from django.db.models import Q

    total_reimbursed = Reimbursement.objects.filter(status="paid").aggregate(total=Sum("amount"))["total"] or 0
    total_contracts = Contract.objects.filter(status="active").aggregate(total=Sum("amount"))["total"] or 0
    total_budget = Budget.objects.filter(status="active").aggregate(total=Sum("total_amount"))["total"] or 0
    used_budget = Budget.objects.filter(status="active").aggregate(total=Sum("used_amount"))["total"] or 0

    pending_reimbursements = Reimbursement.objects.filter(status__in=["pending", "approving"]).aggregate(total=Sum("amount"))["total"] or 0
    pending_loans = Loan.objects.filter(status="pending").aggregate(total=Sum("amount"))["total"] or 0

    return JsonResponse({
        "reimbursement": {
            "total_paid": float(total_reimbursed),
            "pending_amount": float(pending_reimbursements),
            "count_pending": Reimbursement.objects.filter(status__in=["pending", "approving"]).count(),
            "count_paid": Reimbursement.objects.filter(status="paid").count(),
        },
        "contracts": {
            "active_count": Contract.objects.filter(status="active").count(),
            "active_amount": float(total_contracts),
            "expiring_soon": Contract.objects.filter(status="active").count(),
        },
        "budget": {
            "total": float(total_budget),
            "used": float(used_budget),
            "remaining": float(total_budget - used_budget),
            "usage_rate": round(used_budget / total_budget * 100, 2) if total_budget > 0 else 0,
        },
        "invoices": {
            "total": Invoice.objects.count(),
            "unverified": Invoice.objects.filter(status="unverified").count(),
            "amount_in": Invoice.objects.filter(direction="in").aggregate(total=Sum("total_amount"))["total"] or 0,
            "amount_out": Invoice.objects.filter(direction="out").aggregate(total=Sum("total_amount"))["total"] or 0,
        },
        "loans_pending": {
            "count": Loan.objects.filter(status="pending").count(),
            "amount": float(pending_loans),
        },
    })
