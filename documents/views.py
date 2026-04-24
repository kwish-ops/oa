from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Sum


@require_GET
@staff_member_required
def document_stats(request):
    from documents.models import Document, DocumentCategory, DocumentStar
    return JsonResponse({
        "total_documents": Document.objects.count(),
        "public_documents": Document.objects.filter(is_public=True).count(),
        "total_downloads": Sum("download_count").resolve_expression if Document.objects.exists() else 0,
        "categories": DocumentCategory.objects.filter(is_active=True).count(),
        "stars": DocumentStar.objects.count(),
    })
