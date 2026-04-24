from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.contrib.admin.views.decorators import staff_member_required


@require_GET
@staff_member_required
def announcement_stats(request):
    from admin_office.models import Announcement, Meeting, Seal, Visitor, Asset
    from django.db.models import Count

    return JsonResponse({
        "announcements": Announcement.objects.count(),
        "published": Announcement.objects.filter(status="published").count(),
        "meetings_total": Meeting.objects.count(),
        "meetings_today": Meeting.objects.filter(start_time__date__gte="2024-01-01").count(),
        "seals_available": Seal.objects.filter(status="available").count(),
        "visitors_today": Visitor.objects.filter(visit_time__date__gte="2024-01-01").count(),
        "assets_total": Asset.objects.count(),
        "assets_in_use": Asset.objects.filter(status="in_use").count(),
    })
