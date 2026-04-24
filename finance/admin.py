from django.contrib import admin
from .models import (
    CostCenter, Budget, Reimbursement, ReimbursementItem,
    Contract, ContractPayment, Invoice, Loan,
    Vehicle, VehicleRequest, Dormitory, DormitoryOccupant,
)


class ReimbursementItemInline(admin.TabularInline):
    model = ReimbursementItem
    extra = 1


class ContractPaymentInline(admin.TabularInline):
    model = ContractPayment
    extra = 1


@admin.register(CostCenter)
class CostCenterAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "department", "manager", "budget_year", "actual_spent")
    list_filter = ("status", "department")
    search_fields = ("name", "code")


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ("department", "name", "year", "month", "category", "total_amount", "used_amount", "usage_rate", "status")
    list_filter = ("year", "status", "department", "category")
    search_fields = ("name", "department__name")
    list_editable = ("total_amount",)


@admin.register(Reimbursement)
class ReimbursementAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "applicant", "department", "reimbursement_type", "amount", "status", "created_at")
    list_filter = ("reimbursement_type", "status", "department", "cost_center")
    search_fields = ("code", "title", "applicant__username", "description")
    date_hierarchy = "created_at"
    inlines = [ReimbursementItemInline]


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "contract_type", "party_a", "party_b", "amount", "start_date", "end_date", "status")
    list_filter = ("contract_type", "status", "department")
    search_fields = ("name", "code", "party_a", "party_b")
    date_hierarchy = "start_date"
    inlines = [ContractPaymentInline]


@admin.register(ContractPayment)
class ContractPaymentAdmin(admin.ModelAdmin):
    list_display = ("contract", "term", "planned_amount", "actual_amount", "planned_date", "actual_date", "status")
    list_filter = ("status", "contract__contract_type")
    search_fields = ("contract__name", "description")


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("number", "direction", "invoice_type", "total_amount", "seller", "buyer", "invoice_date", "status")
    list_filter = ("invoice_type", "status", "direction")
    search_fields = ("number", "seller", "buyer")
    date_hierarchy = "invoice_date"


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("applicant", "amount", "reason", "expected_repay_date", "actual_repay_date", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("applicant__username", "reason")


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("plate_no", "brand", "color", "driver", "phone", "status")
    list_filter = ("status",)
    search_fields = ("plate_no", "brand", "driver")


@admin.register(VehicleRequest)
class VehicleRequestAdmin(admin.ModelAdmin):
    list_display = ("applicant", "vehicle", "destination", "start_time", "end_time", "mileage", "status")
    list_filter = ("status",)
    search_fields = ("applicant__username", "destination")


@admin.register(Dormitory)
class DormitoryAdmin(admin.ModelAdmin):
    list_display = ("building", "room_no", "floor", "capacity", "current_occupants", "price_per_month", "status")
    list_filter = ("status", "building", "floor")


@admin.register(DormitoryOccupant)
class DormitoryOccupantAdmin(admin.ModelAdmin):
    list_display = ("dormitory", "employee", "check_in_date", "check_out_date")
    list_filter = ("check_in_date",)
    search_fields = ("employee__real_name", "dormitory__building")
