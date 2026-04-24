from django.contrib import admin
from django.utils.html import format_html
from .models import User, Role, UserRole, LoginLog, DataPermission, UserPreference, OperationLog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "employee_no", "phone", "department", "position", "status", "last_login", "date_joined")
    list_filter = ("status", "gender", "department", "position", "is_staff", "is_active")
    search_fields = ("username", "employee_no", "phone", "email", "first_name", "last_name")
    readonly_fields = ("last_login", "last_login_ip", "date_joined", "password_changed_at")
    ordering = ("-date_joined",)
    fieldsets = (
        ("基本信息", {"fields": ("username", "password", "employee_no", "email", "phone", "avatar", "gender", "first_name", "last_name")}),
        ("组织信息", {"fields": ("department", "position", "direct_manager", "join_date")}),
        ("第三方绑定", {"fields": ("wechat_id", "dingtalk_id")}),
        ("账号状态", {"fields": ("status", "is_active", "is_staff", "is_superuser", "account_expires_at", "password_changed_at")}),
        ("登录信息", {"fields": ("last_login_ip", "last_login")}),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.set_password(obj.password if obj.password else "123456")
        super().save_model(request, obj, form, change)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_system", "sort", "created_at")
    search_fields = ("name", "code")
    filter_horizontal = ("permissions",)
    list_editable = ("sort",)


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "created_at")
    list_filter = ("role",)
    search_fields = ("user__username", "role__name")


@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ("username", "ip_address", "browser", "os_platform", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("username", "ip_address")
    date_hierarchy = "created_at"
    readonly_fields = ("user", "username", "ip_address", "browser", "os_platform", "device", "status", "message", "created_at")


@admin.register(DataPermission)
class DataPermissionAdmin(admin.ModelAdmin):
    list_display = ("role", "scope", "created_at")
    list_filter = ("scope",)
    filter_horizontal = ("custom_departments",)


@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "theme", "language", "notify_email", "notify_wechat", "updated_at")
    list_filter = ("theme", "language")
    search_fields = ("user__username",)


@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "module", "request_method", "ip_address", "execution_time", "created_at")
    list_filter = ("module", "request_method", "created_at")
    search_fields = ("action", "module", "content", "user__username")
    date_hierarchy = "created_at"
    readonly_fields = ("user", "action", "module", "content", "request_method", "request_url", "ip_address", "user_agent", "execution_time", "created_at")
