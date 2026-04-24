from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count


@require_GET
@staff_member_required
def org_chart(request):
    from organization.models import Department, Position
    from django.db.models import Count

    departments = Department.objects.filter(is_active=True).select_related("manager", "parent")
    data = []
    for dept in departments:
        data.append({
            "id": dept.id,
            "name": dept.name,
            "parent_id": dept.parent_id,
            "manager": dept.manager.username if dept.manager else "",
            "user_count": dept.user_department_set.filter(status="active").count(),
            "position_count": Position.objects.filter(department=dept, is_active=True).count(),
        })
    return JsonResponse({"departments": data, "total": Department.objects.filter(is_active=True).count()})
