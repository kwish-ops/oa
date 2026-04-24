from django.contrib import admin
from .models import (
    ProcessCategory, ProcessTemplate, ProcessNode,
    ProcessInstance, ApprovalRecord, ApprovalTask,
    ApprovalDelegate, ProcessCc,
)


@admin.register(ProcessCategory)
class ProcessCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "icon", "sort", "is_active")
    search_fields = ("name", "code")
    list_editable = ("sort",)


@admin.register(ProcessTemplate)
class ProcessTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "type", "code", "status", "sort", "created_by", "created_at")
    list_filter = ("type", "status", "category")
    search_fields = ("name", "code", "description")
    list_editable = ("sort",)


@admin.register(ProcessNode)
class ProcessNodeAdmin(admin.ModelAdmin):
    list_display = ("template", "node_name", "node_type", "approver_type", "sign_type", "sort")
    list_filter = ("node_type", "approver_type", "sign_type")
    search_fields = ("node_name", "template__name")
    filter_horizontal = ("approvers", "roles")


@admin.register(ProcessInstance)
class ProcessInstanceAdmin(admin.ModelAdmin):
    list_display = ("title", "template", "applicant", "applicant_department", "status", "urgency", "current_node", "duration_hours", "created_at")
    list_filter = ("status", "urgency", "template", "created_at")
    search_fields = ("title", "applicant__username", "applicant__employee_no")
    date_hierarchy = "created_at"


@admin.register(ApprovalRecord)
class ApprovalRecordAdmin(admin.ModelAdmin):
    list_display = ("process", "node", "operator", "action", "comment", "duration_minutes", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("process__title", "operator__username", "comment")
    readonly_fields = ("process", "node", "operator", "action", "comment", "attachments", "duration_minutes", "created_at")


@admin.register(ApprovalTask)
class ApprovalTaskAdmin(admin.ModelAdmin):
    list_display = ("process", "node", "assignee", "delegated_from", "status", "due_time", "created_at", "handled_at")
    list_filter = ("status", "node__node_type")
    search_fields = ("process__title", "assignee__username")


@admin.register(ApprovalDelegate)
class ApprovalDelegateAdmin(admin.ModelAdmin):
    list_display = ("delegator", "delegatee", "scope", "start_at", "end_at", "status")
    list_filter = ("status", "scope")
    search_fields = ("delegator__username", "delegatee__username")
    filter_horizontal = ("processes",)


@admin.register(ProcessCc)
class ProcessCcAdmin(admin.ModelAdmin):
    list_display = ("process", "cc_user", "cc_from", "is_read", "read_at", "created_at")
    list_filter = ("is_read",)
    search_fields = ("process__title", "cc_user__username")
