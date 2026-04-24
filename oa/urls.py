from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from collaboration.views import dashboard

admin.site.site_header = "OA 办公自动化系统"
admin.site.site_title = "OA 系统管理后台"
admin.site.index_title = "系统概览"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", dashboard, name="dashboard"),
    path("api/users/", include("users.urls")),
    path("api/organization/", include("organization.urls")),
    path("api/approval/", include("approval.urls")),
    path("api/admin-office/", include("admin_office.urls")),
    path("api/hr/", include("hr.urls")),
    path("api/collaboration/", include("collaboration.urls")),
    path("api/documents/", include("documents.urls")),
    path("api/finance/", include("finance.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
