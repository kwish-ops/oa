from django.contrib import admin
from .models import Task, TaskComment, TaskLog, CalendarEvent, MessageTemplate, Message, WorkLog, WeeklyReport


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "task_type", "creator", "assignee", "department", "priority", "status", "progress", "due_date", "created_at")
    list_filter = ("priority", "status", "task_type", "department", "due_date")
    search_fields = ("title", "description", "tags", "assignee__username", "creator__username")
    date_hierarchy = "created_at"
    autocomplete_fields = ("creator", "assignee", "department", "parent", "watchers", "collaborators")


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ("task", "user", "content", "parent", "created_at")
    list_filter = ("created_at",)
    search_fields = ("content", "user__username", "task__title")


@admin.register(TaskLog)
class TaskLogAdmin(admin.ModelAdmin):
    list_display = ("task", "user", "action", "field_name", "created_at")
    list_filter = ("action",)
    search_fields = ("task__title", "user__username", "content")


@admin.register(CalendarEvent)
class CalendarEventAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "event_type", "color", "start_at", "end_at", "is_all_day", "is_public")
    list_filter = ("event_type", "color", "is_all_day", "is_public", "repeat_type")
    search_fields = ("title", "user__username", "location")


@admin.register(MessageTemplate)
class MessageTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "title", "is_active", "updated_at")
    list_filter = ("category", "is_active")
    search_fields = ("name", "title", "content")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("receiver", "title", "message_type", "is_read", "read_at", "is_withdrawn", "created_at")
    list_filter = ("message_type", "is_read", "is_withdrawn")
    search_fields = ("title", "content", "receiver__username", "sender__username")
    date_hierarchy = "created_at"


@admin.register(WorkLog)
class WorkLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "hours_worked", "mood", "share_scope", "manager_rating", "created_at")
    list_filter = ("mood", "share_scope", "date")
    search_fields = ("user__username", "content")
    date_hierarchy = "date"


@admin.register(WeeklyReport)
class WeeklyReportAdmin(admin.ModelAdmin):
    list_display = ("user", "report_type", "period", "hours_total", "created_at")
    list_filter = ("report_type",)
    search_fields = ("user__username", "period", "work_summary")
    date_hierarchy = "created_at"
