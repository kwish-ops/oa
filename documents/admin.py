from django.contrib import admin
from .models import (
    DocumentCategory, Document, DocumentVersion, DocumentPermission,
    DocumentComment, DocumentStar, DocDownloadLog, DocumentTrash, ShareLink,
)


@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "parent", "icon", "sort", "is_active")
    list_filter = ("is_active", "parent")
    search_fields = ("name", "code")
    list_editable = ("sort",)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "category", "version", "file_size", "download_count", "view_count", "is_public", "is_watermark", "created_at")
    list_filter = ("category", "is_public", "is_watermark", "file_type")
    search_fields = ("title", "description", "tags", "user__username")
    date_hierarchy = "created_at"
    readonly_fields = ("file_size", "file_type", "download_count", "view_count")


@admin.register(DocumentVersion)
class DocumentVersionAdmin(admin.ModelAdmin):
    list_display = ("document", "version", "modifier", "file_size", "change_log", "created_at")
    list_filter = ("version",)
    search_fields = ("document__title", "change_log")


@admin.register(DocumentPermission)
class DocumentPermissionAdmin(admin.ModelAdmin):
    list_display = ("document", "user", "department", "permission")
    list_filter = ("permission",)
    search_fields = ("document__title", "user__username")


@admin.register(DocumentComment)
class DocumentCommentAdmin(admin.ModelAdmin):
    list_display = ("document", "user", "parent", "content", "created_at")
    list_filter = ("created_at",)
    search_fields = ("content", "user__username", "document__title")


@admin.register(DocumentStar)
class DocumentStarAdmin(admin.ModelAdmin):
    list_display = ("document", "user", "created_at")
    list_filter = ("created_at",)


@admin.register(DocDownloadLog)
class DocDownloadLogAdmin(admin.ModelAdmin):
    list_display = ("document", "user", "ip_address", "created_at")
    list_filter = ("created_at",)
    search_fields = ("document__title", "user__username")


@admin.register(DocumentTrash)
class DocumentTrashAdmin(admin.ModelAdmin):
    list_display = ("document", "deleted_by", "deleted_at", "expire_at", "is_recovered")
    list_filter = ("is_recovered",)
    readonly_fields = ("document", "deleted_by", "deleted_at", "expire_at")


@admin.register(ShareLink)
class ShareLinkAdmin(admin.ModelAdmin):
    list_display = ("document", "code", "download_count", "download_limit", "view_count", "is_active", "expire_at")
    list_filter = ("is_active",)
    search_fields = ("document__title", "code")
