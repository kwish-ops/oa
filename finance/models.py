from django.db import models
from django.conf import settings


class CostCenter(models.Model):
    name = models.CharField("成本中心名称", max_length=100, unique=True)
    code = models.CharField("成本中心编码", max_length=50, unique=True, blank=True)
    department = models.ForeignKey("organization.Department", verbose_name="所属部门", on_delete=models.CASCADE, related_name="cost_centers")
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="负责人", on_delete=models.SET_NULL, null=True, blank=True, related_name="managed_cost_centers")
    budget_year = models.DecimalField("年度预算", max_digits=15, decimal_places=2, default=0)
    actual_spent = models.DecimalField("实际支出", max_digits=15, decimal_places=2, default=0)
    status = models.CharField("状态", max_length=20, choices=(("active", "启用"), ("inactive", "停用")), default="active")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "成本中心"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name

    @property
    def remaining(self):
        return self.budget_year - self.actual_spent


class Budget(models.Model):
    STATUS_CHOICES = (("active", "生效"), ("expired", "已过期"), ("cancelled", "已取消"))

    department = models.ForeignKey("organization.Department", verbose_name="部门", on_delete=models.CASCADE, related_name="budgets")
    cost_center = models.ForeignKey(CostCenter, verbose_name="成本中心", on_delete=models.SET_NULL, null=True, blank=True, related_name="budgets")
    name = models.CharField("预算名称", max_length=200)
    year = models.IntegerField("年份")
    month = models.IntegerField("月份", blank=True, null=True, help_text="为空则为年度预算")
    category = models.CharField("预算类别", max_length=50, blank=True, default="")
    total_amount = models.DecimalField("预算总额", max_digits=15, decimal_places=2)
    used_amount = models.DecimalField("已用金额", max_digits=15, decimal_places=2, default=0)
    warning_threshold = models.DecimalField("预警阈值(%)", max_digits=4, decimal_places=1, default=90.0)
    description = models.TextField("预算说明", blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "预算管理"
        verbose_name_plural = verbose_name
        unique_together = ("department", "year", "month", "category")
        ordering = ["-year", "-month"]

    def __str__(self):
        period = f"{self.year}年{self.month}月" if self.month else f"{self.year}年"
        return f"{self.department.name} - {self.name} - {period}"

    @property
    def remaining(self):
        return self.total_amount - self.used_amount

    @property
    def usage_rate(self):
        if self.total_amount == 0:
            return 0
        return round(self.used_amount / self.total_amount * 100, 2)

    @property
    def is_warning(self):
        return self.usage_rate >= self.warning_threshold


class Reimbursement(models.Model):
    TYPE_CHOICES = (
        ("travel", "差旅费"), ("meal", "餐费"), ("transport", "交通费"),
        ("office", "办公费"), ("communication", "通讯费"), ("training", "培训费"),
        ("housing", "房租"), ("other", "其他"),
    )
    STATUS_CHOICES = (
        ("draft", "草稿"), ("pending", "待审批"), ("approving", "审批中"),
        ("approved", "已通过"), ("rejected", "已驳回"), ("paying", "打款中"), ("paid", "已打款"),
    )

    code = models.CharField("报销单号", max_length=50, unique=True, blank=True)
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="申请人", on_delete=models.CASCADE, related_name="reimbursements")
    department = models.ForeignKey("organization.Department", verbose_name="所属部门", on_delete=models.SET_NULL, null=True, blank=True, related_name="reimbursements")
    cost_center = models.ForeignKey(CostCenter, verbose_name="成本中心", on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField("报销标题", max_length=200)
    reimbursement_type = models.CharField("报销类型", max_length=20, choices=TYPE_CHOICES)
    amount = models.DecimalField("报销总额", max_digits=12, decimal_places=2, default=0)
    description = models.TextField("报销说明", blank=True, default="")
    payment_account = models.CharField("收款账户", max_length=100, blank=True, default="")
    payment_note = models.CharField("打款凭证号", max_length=100, blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="draft")
    attachments = models.FileField("凭证附件", upload_to="reimbursements/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)
    approved_at = models.DateTimeField("审批完成时间", blank=True, null=True)
    paid_at = models.DateTimeField("打款时间", blank=True, null=True)

    class Meta:
        verbose_name = "费用报销"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.code or self.title} - {self.applicant.username}"


class ReimbursementItem(models.Model):
    reimbursement = models.ForeignKey(Reimbursement, verbose_name="报销单", on_delete=models.CASCADE, related_name="items")
    date = models.DateField("消费日期")
    category = models.CharField("费用类别", max_length=50, blank=True, default="")
    amount = models.DecimalField("金额", max_digits=10, decimal_places=2)
    description = models.CharField("说明", max_length=200, blank=True, default="")
    invoice_no = models.CharField("发票号", max_length=50, blank=True, default="")
    attachments = models.FileField("发票附件", upload_to="reimbursement_items/", blank=True, null=True)

    class Meta:
        verbose_name = "报销明细"
        verbose_name_plural = verbose_name
        ordering = ["date"]

    def __str__(self):
        return f"{self.reimbursement} - {self.category} ¥{self.amount}"


class Contract(models.Model):
    TYPE_CHOICES = (
        ("sales", "销售合同"), ("purchase", "采购合同"), ("service", "服务合同"),
        ("lease", "租赁合同"), ("labor", "劳务合同"), ("cooperation", "合作协议"),
        ("other", "其他"),
    )
    STATUS_CHOICES = (
        ("draft", "草稿"), ("pending", "待审批"), ("active", "执行中"),
        ("completed", "已完成"), ("expired", "已到期"), ("terminated", "已终止"),
    )

    code = models.CharField("合同编号", max_length=50, unique=True)
    name = models.CharField("合同名称", max_length=200)
    contract_type = models.CharField("合同类型", max_length=20, choices=TYPE_CHOICES)
    party_a = models.CharField("甲方", max_length=200, blank=True, default="")
    party_b = models.CharField("乙方", max_length=200, blank=True, default="")
    party_b_contact = models.CharField("乙方联系人", max_length=100, blank=True, default="")
    party_b_phone = models.CharField("乙方电话", max_length=20, blank=True, default="")
    amount = models.DecimalField("合同金额", max_digits=15, decimal_places=2, default=0)
    start_date = models.DateField("开始日期", blank=True, null=True)
    end_date = models.DateField("结束日期", blank=True, null=True)
    term_months = models.IntegerField("合同期限(月)", default=0)
    payment_terms = models.TextField("付款条款", blank=True, default="")
    responsible_person = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="负责人", on_delete=models.SET_NULL, null=True, blank=True, related_name="responsible_contracts")
    department = models.ForeignKey("organization.Department", verbose_name="所属部门", on_delete=models.SET_NULL, null=True, blank=True, related_name="contracts")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="draft")
    content = models.TextField("合同内容", blank=True, default="")
    terms = models.TextField("合同条款", blank=True, default="")
    attachments = models.FileField("合同文件", upload_to="contracts/", blank=True, null=True)
    tags = models.CharField("标签", max_length=200, blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "合同管理"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class ContractPayment(models.Model):
    STATUS_CHOICES = (("pending", "待付款"), ("paid", "已付款"), ("cancelled", "已取消"), ("overdue", "已逾期"))

    contract = models.ForeignKey(Contract, verbose_name="合同", on_delete=models.CASCADE, related_name="payments")
    term = models.IntegerField("期数")
    description = models.CharField("付款说明", max_length=200, blank=True, default="")
    planned_amount = models.DecimalField("计划金额", max_digits=12, decimal_places=2)
    actual_amount = models.DecimalField("实际金额", max_digits=12, decimal_places=2, blank=True, null=True)
    planned_date = models.DateField("计划日期")
    actual_date = models.DateField("实际日期", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    invoice_no = models.CharField("发票号", max_length=50, blank=True, default="")
    attachment = models.FileField("付款凭证", upload_to="contract_payments/", blank=True, null=True)
    notes = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "合同付款"
        verbose_name_plural = verbose_name
        ordering = ["contract", "term"]

    def __str__(self):
        return f"{self.contract.name} - 第{self.term}期"


class Invoice(models.Model):
    TYPE_CHOICES = (("special", "专用发票"), ("normal", "普通发票"), ("electronic", "电子发票"), ("receipt", "收据"))
    STATUS_CHOICES = (("unverified", "未验证"), ("verified", "已验证"), ("reimbursed", "已报销"), ("cancelled", "已作废"))
    DIRECTION_CHOICES = (("in", "进项"), ("out", "销项"))

    code = models.CharField("发票代码", max_length=50, blank=True, default="")
    number = models.CharField("发票号码", max_length=50, unique=True)
    direction = models.CharField("方向", max_length=10, choices=DIRECTION_CHOICES, default="in")
    invoice_type = models.CharField("发票类型", max_length=20, choices=TYPE_CHOICES)
    amount = models.DecimalField("金额", max_digits=12, decimal_places=2)
    tax_amount = models.DecimalField("税额", max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField("价税合计", max_digits=12, decimal_places=2)
    tax_rate = models.DecimalField("税率(%)", max_digits=4, decimal_places=2, blank=True, null=True)
    seller = models.CharField("销售方", max_length=200, blank=True, default="")
    buyer = models.CharField("购买方", max_length=200, blank=True, default="")
    items = models.TextField("货物/服务明细", blank=True, default="")
    invoice_date = models.DateField("开票日期")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="unverified")
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="申请人", on_delete=models.CASCADE, null=True, blank=True, related_name="invoices")
    reimbursement = models.ForeignKey(Reimbursement, verbose_name="关联报销", on_delete=models.SET_NULL, null=True, blank=True, related_name="invoices_used")
    contract = models.ForeignKey(Contract, verbose_name="关联合同", on_delete=models.SET_NULL, null=True, blank=True, related_name="invoices")
    attachments = models.FileField("发票扫描件", upload_to="invoices/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "发票管理"
        verbose_name_plural = verbose_name
        ordering = ["-invoice_date"]

    def __str__(self):
        return f"{self.number} - ¥{self.total_amount}"


class Loan(models.Model):
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已审批"), ("rejected", "已驳回"), ("repaid", "已还清"))

    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="借款人", on_delete=models.CASCADE, related_name="loans")
    amount = models.DecimalField("借款金额", max_digits=12, decimal_places=2)
    reason = models.TextField("借款事由")
    expected_repay_date = models.DateField("预计还款日期")
    actual_repay_date = models.DateField("实际还款日期", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    attachments = models.FileField("附件", upload_to="loans/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "借款申请"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.applicant.username} - ¥{self.amount} - {self.get_status_display()}"


class Vehicle(models.Model):
    STATUS_CHOICES = (("idle", "空闲"), ("in_use", "使用中"), ("maintenance", "维修中"))

    plate_no = models.CharField("车牌号", max_length=20, unique=True)
    brand = models.CharField("品牌型号", max_length=50, blank=True, default="")
    color = models.CharField("颜色", max_length=20, blank=True, default="")
    driver = models.CharField("司机", max_length=50, blank=True, default="")
    phone = models.CharField("联系电话", max_length=11, blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="idle")
    notes = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "车辆管理"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.plate_no} ({self.brand})"


class VehicleRequest(models.Model):
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已审批"), ("rejected", "已驳回"), ("completed", "已完成"))

    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="申请人", on_delete=models.CASCADE, related_name="vehicle_requests")
    vehicle = models.ForeignKey(Vehicle, verbose_name="车辆", on_delete=models.SET_NULL, null=True, blank=True, related_name="requests")
    start_time = models.DateTimeField("用车时间")
    end_time = models.DateTimeField("预计归还时间")
    destination = models.CharField("目的地", max_length=200)
    reason = models.TextField("用车事由", blank=True, default="")
    passenger_count = models.IntegerField("乘车人数", default=1)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    actual_start = models.DateTimeField("实际出发", blank=True, null=True)
    actual_end = models.DateTimeField("实际归还", blank=True, null=True)
    mileage = models.IntegerField("行驶里程(公里)", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "用车申请"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.applicant.username} - {self.destination}"


class Dormitory(models.Model):
    STATUS_CHOICES = (("available", "可入住"), ("full", "已满"), ("maintenance", "维修中"))

    building = models.CharField("楼栋", max_length=50)
    room_no = models.CharField("房间号", max_length=20)
    capacity = models.IntegerField("容纳人数", default=4)
    current_occupants = models.IntegerField("当前入住", default=0)
    floor = models.IntegerField("楼层", default=1)
    price_per_month = models.DecimalField("月租金", max_digits=8, decimal_places=2, default=0)
    facilities = models.TextField("设施配置", blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="available")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        unique_together = ("building", "room_no")
        verbose_name = "宿舍"
        verbose_name_plural = verbose_name
        ordering = ["building", "room_no"]

    def __str__(self):
        return f"{self.building} - {self.room_no}"


class DormitoryOccupant(models.Model):
    dormitory = models.ForeignKey(Dormitory, verbose_name="宿舍", on_delete=models.CASCADE, related_name="occupants")
    employee = models.ForeignKey("hr.Employee", verbose_name="入住员工", on_delete=models.CASCADE, related_name="dormitories")
    check_in_date = models.DateField("入住日期")
    check_out_date = models.DateField("退宿日期", blank=True, null=True)
    remarks = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        unique_together = ("dormitory", "employee")
        verbose_name = "宿舍入住"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.dormitory} - {self.employee.real_name}"
