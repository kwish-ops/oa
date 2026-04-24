from django.contrib import admin
from .models import Company, BranchCompany, JobLevel, Department, Position


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "legal_person", "registered_capital", "status")
    list_filter = ("status",)
    search_fields = ("name", "code", "legal_person")


@admin.register(BranchCompany)
class BranchCompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "manager", "contact_phone", "is_active")
    list_filter = ("company", "is_active")
    search_fields = ("name", "manager")


@admin.register(JobLevel)
class JobLevelAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "level", "salary_min", "salary_max", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code")
    list_editable = ("level",)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "company", "branch", "parent", "manager", "order", "is_active")
    list_filter = ("is_active", "parent", "company", "branch")
    search_fields = ("name", "code")
    list_editable = ("order",)


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "department", "job_level", "level", "headcount", "is_active")
    list_filter = ("department", "is_active", "level", "job_level")
    search_fields = ("name", "code")
