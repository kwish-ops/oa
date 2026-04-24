from django.contrib import admin
from .models import (
    Announcement, AnnouncementRead, Schedule, MeetingRoom, Meeting,
    MeetingSignIn, Seal, SealUsage, Visitor, DutySchedule,
    OfficeSupplyCategory, OfficeSupply, SupplyRequest, SupplyRequestItem,
    SupplyInventory, Asset, AssetTransfer, Archive,
)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "priority", "status", "visibility", "publisher", "publish_at", "view_count", "is_pinned")
    list_filter = ("priority", "status", "visibility", "is_pinned")
    search_fields = ("title", "content")
    date_hierarchy = "publish_at"


@admin.register(AnnouncementRead)
class AnnouncementReadAdmin(admin.ModelAdmin):
    list_display = ("announcement", "user", "read_count", "last_read_at")
    list_filter = ("announcement",)
    search_fields = ("announcement__title", "user__username")


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "schedule_type", "start_at", "end_at", "is_all_day", "is_public")
    list_filter = ("schedule_type", "color", "is_all_day", "is_public")
    search_fields = ("title", "description", "user__username")


@admin.register(MeetingRoom)
class MeetingRoomAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "location", "floor", "capacity", "is_available", "requires_approval")
    list_filter = ("is_available", "requires_approval", "floor")
    search_fields = ("name", "code", "location")


@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ("title", "meeting_type", "room", "organizer", "start_time", "end_time", "is_repeat", "status")
    list_filter = ("meeting_type", "status", "is_repeat", "room")
    search_fields = ("title", "description")
    date_hierarchy = "start_time"


@admin.register(MeetingSignIn)
class MeetingSignInAdmin(admin.ModelAdmin):
    list_display = ("meeting", "user", "signed_at")
    list_filter = ("meeting",)


@admin.register(Seal)
class SealAdmin(admin.ModelAdmin):
    list_display = ("name", "seal_type", "code", "keeper", "department", "status")
    list_filter = ("seal_type", "status", "department")
    search_fields = ("name", "code")


@admin.register(SealUsage)
class SealUsageAdmin(admin.ModelAdmin):
    list_display = ("seal", "applicant", "usage_type", "document_name", "status", "start_time", "actual_return_time")
    list_filter = ("status", "usage_type", "seal__seal_type")
    search_fields = ("applicant__username", "document_name", "reason")


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "company", "host", "visit_time", "status", "visitor_count")
    list_filter = ("status", "visit_time")
    search_fields = ("name", "phone", "company", "host__username")
    date_hierarchy = "visit_time"


@admin.register(DutySchedule)
class DutyScheduleAdmin(admin.ModelAdmin):
    list_display = ("date", "shift", "duty_person", "backup_person", "contact_phone")
    list_filter = ("shift", "date")
    search_fields = ("duty_person__username", "backup_person__username")


@admin.register(OfficeSupplyCategory)
class OfficeSupplyCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent")
    search_fields = ("name",)


@admin.register(OfficeSupply)
class OfficeSupplyAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "category", "stock_quantity", "min_quantity", "price", "status")
    list_filter = ("category", "status")
    search_fields = ("name", "code")


@admin.register(SupplyRequest)
class SupplyRequestAdmin(admin.ModelAdmin):
    list_display = ("applicant", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("applicant__username",)


@admin.register(SupplyInventory)
class SupplyInventoryAdmin(admin.ModelAdmin):
    list_display = ("supply", "change_type", "quantity", "before_quantity", "after_quantity", "operator", "created_at")
    list_filter = ("change_type",)
    search_fields = ("supply__name",)


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "category", "brand", "user", "department", "location", "status", "purchase_date")
    list_filter = ("status", "category", "department", "source")
    search_fields = ("name", "code", "brand")
    date_hierarchy = "purchase_date"


@admin.register(AssetTransfer)
class AssetTransferAdmin(admin.ModelAdmin):
    list_display = ("asset", "from_user", "to_user", "created_by", "created_at")
    list_filter = ("created_at",)


@admin.register(Archive)
class ArchiveAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "archive_no", "security_level", "creator", "tags", "created_at")
    list_filter = ("category", "security_level")
    search_fields = ("title", "archive_no", "tags")
    date_hierarchy = "created_at"
