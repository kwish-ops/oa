from django.contrib import admin
from .models import (
    Employee, Onboarding, Probation, Resignation, EmploymentContract,
    AttendanceRule, WorkSchedule, Attendance, AttendanceCorrection, Overtime,
    Leave, LeaveQuota, Training, TrainingRecord, Salary, Performance,
    EmployeeTransfer,
)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("real_name", "user", "department", "position", "status", "entry_date", "probation_end_date", "contract_end")
    list_filter = ("status", "gender", "education", "department", "position")
    search_fields = ("real_name", "user__username", "id_card", "phone", "email")
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("user", "department", "position")


@admin.register(Onboarding)
class OnboardingAdmin(admin.ModelAdmin):
    list_display = ("candidate_name", "department", "position", "entry_date", "status", "created_at")
    list_filter = ("status", "entry_date")
    search_fields = ("candidate_name",)


@admin.register(Probation)
class ProbationAdmin(admin.ModelAdmin):
    list_display = ("employee", "apply_date", "actual_date", "probation_result", "created_at")
    list_filter = ("probation_result",)
    search_fields = ("employee__real_name",)


@admin.register(Resignation)
class ResignationAdmin(admin.ModelAdmin):
    list_display = ("employee", "resign_type", "apply_date", "last_work_date", "handover_status", "status")
    list_filter = ("resign_type", "status", "handover_status")
    search_fields = ("employee__real_name",)


@admin.register(EmploymentContract)
class EmploymentContractAdmin(admin.ModelAdmin):
    list_display = ("employee", "contract_type", "start_date", "end_date", "term_months", "status")
    list_filter = ("contract_type", "status")


@admin.register(AttendanceRule)
class AttendanceRuleAdmin(admin.ModelAdmin):
    list_display = ("name", "start_time", "end_time", "late_threshold", "allow_field_check", "is_active")
    list_filter = ("is_active",)


@admin.register(WorkSchedule)
class WorkScheduleAdmin(admin.ModelAdmin):
    list_display = ("employee", "date", "shift", "start_time", "end_time", "rule")
    list_filter = ("shift", "date")
    search_fields = ("employee__real_name",)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("employee", "date", "type", "time", "status", "device", "location")
    list_filter = ("status", "type", "device", "date")
    search_fields = ("employee__real_name", "location")
    date_hierarchy = "date"


@admin.register(AttendanceCorrection)
class AttendanceCorrectionAdmin(admin.ModelAdmin):
    list_display = ("employee", "date", "target_type", "target_time", "reason", "status")
    list_filter = ("status", "reason", "target_type")
    search_fields = ("employee__real_name",)


@admin.register(Overtime)
class OvertimeAdmin(admin.ModelAdmin):
    list_display = ("employee", "overtime_type", "start_time", "end_time", "hours", "compensation", "status")
    list_filter = ("overtime_type", "compensation", "status")
    search_fields = ("employee__real_name", "reason")


@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ("employee", "leave_type", "start_date", "end_date", "duration", "status", "created_at")
    list_filter = ("leave_type", "status")
    search_fields = ("employee__real_name", "reason")


@admin.register(LeaveQuota)
class LeaveQuotaAdmin(admin.ModelAdmin):
    list_display = ("employee", "year", "leave_type", "total_days", "used_days", "remaining_days")
    list_filter = ("year", "leave_type")
    search_fields = ("employee__real_name",)


@admin.register(Training)
class TrainingAdmin(admin.ModelAdmin):
    list_display = ("name", "training_type", "instructor", "start_time", "end_time", "cost", "status")
    list_filter = ("training_type", "status", "instructor_type")
    search_fields = ("name", "instructor")


@admin.register(TrainingRecord)
class TrainingRecordAdmin(admin.ModelAdmin):
    list_display = ("training", "employee", "is_signed", "score", "rating")
    list_filter = ("is_signed", "training")


@admin.register(Salary)
class SalaryAdmin(admin.ModelAdmin):
    list_display = ("employee", "year", "month", "base_salary", "net_salary", "status", "payment_date")
    list_filter = ("status", "year", "month")
    search_fields = ("employee__real_name",)


@admin.register(Performance)
class PerformanceAdmin(admin.ModelAdmin):
    list_display = ("employee", "period", "grade", "score", "reviewer", "status", "created_at")
    list_filter = ("grade", "period", "status")
    search_fields = ("employee__real_name",)


@admin.register(EmployeeTransfer)
class EmployeeTransferAdmin(admin.ModelAdmin):
    list_display = ("employee", "transfer_type", "old_department", "new_department", "effective_date", "status")
    list_filter = ("transfer_type", "status")
    search_fields = ("employee__real_name",)
