from django.db import models
from django.conf import settings


class Employee(models.Model):
    STATUS_CHOICES = (("probation", "试用期"), ("regular", "正式"), ("resigned", "已离职"), ("retired", "已退休"))
    GENDER_CHOICES = (("male", "男"), ("female", "女"))
    EDUCATION_CHOICES = (
        ("high_school", "高中"), ("college", "大专"), ("bachelor", "本科"),
        ("master", "硕士"), ("doctor", "博士"),
    )
    MARITAL_CHOICES = (("single", "未婚"), ("married", "已婚"), ("divorced", "离异"))

    user = models.OneToOneField(settings.AUTH_USER_MODEL, verbose_name="用户", on_delete=models.CASCADE, related_name="employee_profile")
    real_name = models.CharField("姓名", max_length=50)
    gender = models.CharField("性别", max_length=10, choices=GENDER_CHOICES, default="male")
    birth_date = models.DateField("出生日期", blank=True, null=True)
    id_card = models.CharField("身份证号", max_length=18, blank=True, default="")
    phone = models.CharField("手机号", max_length=11, blank=True, default="")
    email = models.EmailField("邮箱", blank=True, default="")
    education = models.CharField("学历", max_length=20, choices=EDUCATION_CHOICES, blank=True, default="")
    university = models.CharField("毕业院校", max_length=100, blank=True, default="")
    major = models.CharField("专业", max_length=50, blank=True, default="")
    marital_status = models.CharField("婚姻状态", max_length=20, choices=MARITAL_CHOICES, blank=True, default="")
    native_place = models.CharField("籍贯", max_length=100, blank=True, default="")
    department = models.ForeignKey("organization.Department", verbose_name="部门", on_delete=models.SET_NULL, null=True, blank=True, related_name="hr_employees")
    position = models.ForeignKey("organization.Position", verbose_name="岗位", on_delete=models.SET_NULL, null=True, blank=True, related_name="hr_employees")
    job_title = models.CharField("职称", max_length=50, blank=True, default="")
    entry_date = models.DateField("入职日期")
    probation_end_date = models.DateField("转正日期", blank=True, null=True)
    contract_start = models.DateField("合同开始", blank=True, null=True)
    contract_end = models.DateField("合同截止", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="probation")
    emergency_contact = models.CharField("紧急联系人", max_length=50, blank=True, default="")
    emergency_phone = models.CharField("紧急电话", max_length=11, blank=True, default="")
    address = models.TextField("住址", blank=True, default="")
    bank_account = models.CharField("银行账号", max_length=50, blank=True, default="")
    bank_name = models.CharField("开户行", max_length=100, blank=True, default="")
    photo = models.ImageField("证件照", upload_to="employees/", blank=True, null=True)
    resume = models.FileField("简历", upload_to="employees/resumes/", blank=True, null=True)
    notes = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "员工档案"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.real_name} ({self.user.username})"


class Onboarding(models.Model):
    STATUS_CHOICES = (("pending", "待入职"), ("onboarding", "入职中"), ("completed", "已完成"), ("cancelled", "已取消"))

    candidate_name = models.CharField("候选人姓名", max_length=50)
    position = models.ForeignKey("organization.Position", verbose_name="拟任岗位", on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey("organization.Department", verbose_name="拟任部门", on_delete=models.SET_NULL, null=True, blank=True)
    entry_date = models.DateField("入职日期")
    salary = models.DecimalField("薪资", max_digits=10, decimal_places=2, blank=True, null=True)
    recruiter = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="招聘人", on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    checklist = models.JSONField("入职准备清单", blank=True, null=True)
    notes = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "入职管理"
        verbose_name_plural = verbose_name
        ordering = ["-entry_date"]

    def __str__(self):
        return f"{self.candidate_name} - {self.entry_date}"


class Probation(models.Model):
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已转正"), ("rejected", "未通过"), ("extended", "延长试用"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="probations")
    apply_date = models.DateField("申请日期", auto_now_add=True)
    self_evaluation = models.TextField("自评", blank=True, default="")
    manager_evaluation = models.TextField("主管评价", blank=True, default="")
    probation_result = models.CharField("转正结果", max_length=20, choices=STATUS_CHOICES, default="pending")
    actual_date = models.DateField("实际转正日期", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "转正申请"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee.real_name} - 转正申请"


class Resignation(models.Model):
    TYPE_CHOICES = (("voluntary", "主动离职"), ("dismissal", "辞退"), ("contract_expire", "合同到期"), ("retirement", "退休"))
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已批准"), ("rejected", "已驳回"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="resignations")
    resign_type = models.CharField("离职类型", max_length=20, choices=TYPE_CHOICES)
    reason = models.TextField("离职原因")
    apply_date = models.DateField("申请日期")
    last_work_date = models.DateField("最后工作日")
    handover_person = models.ForeignKey(Employee, verbose_name="交接人", on_delete=models.SET_NULL, null=True, blank=True, related_name="handover_received")
    handover_status = models.CharField("交接状态", max_length=20, choices=(("pending", "未交接"), ("partial", "部分交接"), ("completed", "已完成")), default="pending")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "离职管理"
        verbose_name_plural = verbose_name
        ordering = ["-apply_date"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.get_resign_type_display()}"


class EmploymentContract(models.Model):
    TYPE_CHOICES = (("first", "首次签订"), ("renew", "续签"), ("change", "变更"))
    STATUS_CHOICES = (("active", "有效"), ("expired", "已过期"), ("terminated", "已解除"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="contracts")
    contract_type = models.CharField("合同类型", max_length=20, choices=TYPE_CHOICES)
    start_date = models.DateField("合同开始")
    end_date = models.DateField("合同截止")
    term_months = models.IntegerField("合同期限(月)")
    salary = models.DecimalField("合同薪资", max_digits=10, decimal_places=2)
    attachment = models.FileField("合同文件", upload_to="contracts/", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")
    notes = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "劳动合同"
        verbose_name_plural = verbose_name
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.start_date} ~ {self.end_date}"


class AttendanceRule(models.Model):
    name = models.CharField("规则名称", max_length=100, unique=True)
    work_days = models.CharField("工作日", max_length=20, default="1,2,3,4,5", help_text="1=周一,7=周日")
    start_time = models.TimeField("上班时间", default="09:00:00")
    end_time = models.TimeField("下班时间", default="18:00:00")
    late_threshold = models.IntegerField("迟到阈值(分钟)", default=30)
    early_threshold = models.IntegerField("早退阈值(分钟)", default=30)
    overtime_start = models.TimeField("加班计算起始时间", default="18:00:00")
    overtime_min_minutes = models.IntegerField("加班最低时长(分钟)", default=30)
    check_in_range = models.IntegerField("打卡有效范围(米)", default=200)
    wifi_ssid = models.CharField("WiFi名称", max_length=100, blank=True, default="")
    allow_field_check = models.BooleanField("允许外勤打卡", default=True)
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "考勤规则"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class WorkSchedule(models.Model):
    SHIFT_CHOICES = (("morning", "早班"), ("afternoon", "中班"), ("night", "晚班"), ("full_day", "全天"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="work_schedules")
    date = models.DateField("日期")
    shift = models.CharField("班次", max_length=20, choices=SHIFT_CHOICES, default="full_day")
    start_time = models.TimeField("上班时间")
    end_time = models.TimeField("下班时间")
    rule = models.ForeignKey(AttendanceRule, verbose_name="考勤规则", on_delete=models.SET_NULL, blank=True, null=True)
    notes = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "排班"
        verbose_name_plural = verbose_name
        unique_together = ("employee", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.date} - {self.get_shift_display()}"


class Attendance(models.Model):
    TYPE_CHOICES = (("check_in", "签到"), ("check_out", "签退"))
    STATUS_CHOICES = (
        ("normal", "正常"), ("late", "迟到"), ("early", "早退"),
        ("absent", "缺勤"), ("leave", "请假"), ("field", "外勤"),
    )
    DEVICE_CHOICES = (("web", "网页"), ("app", "APP"), ("wechat", "微信"), ("dingtalk", "钉钉"), ("machine", "考勤机"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="attendances")
    date = models.DateField("日期")
    type = models.CharField("类型", max_length=20, choices=TYPE_CHOICES)
    time = models.TimeField("时间")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="normal")
    device = models.CharField("打卡设备", max_length=20, choices=DEVICE_CHOICES, default="app")
    location = models.CharField("打卡地点", max_length=200, blank=True, default="")
    latitude = models.DecimalField("纬度", max_digits=10, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField("经度", max_digits=10, decimal_places=6, blank=True, null=True)
    address_detail = models.CharField("详细地址", max_length=200, blank=True, default="")
    wifi_name = models.CharField("WiFi名称", max_length=100, blank=True, default="")
    remark = models.CharField("备注", max_length=200, blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "考勤记录"
        verbose_name_plural = verbose_name
        unique_together = ("employee", "date", "type")
        ordering = ["-date", "time"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.date} - {self.get_type_display()}"


class AttendanceCorrection(models.Model):
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已通过"), ("rejected", "已驳回"))
    REASON_CHOICES = (("forgot", "忘记打卡"), ("device", "设备故障"), ("field", "外勤"), ("other", "其他"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="corrections")
    date = models.DateField("补卡日期")
    target_type = models.CharField("补卡类型", max_length=20, choices=Attendance.TYPE_CHOICES)
    target_time = models.TimeField("补卡时间")
    reason = models.CharField("补卡原因", max_length=20, choices=REASON_CHOICES)
    detail = models.TextField("详细说明", blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "补卡申请"
        verbose_name_plural = verbose_name
        ordering = ["-date"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.date} 补卡"


class Overtime(models.Model):
    TYPE_CHOICES = (("workday", "工作日加班"), ("weekend", "周末加班"), ("holiday", "节假日加班"))
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已通过"), ("rejected", "已驳回"), ("cancelled", "已取消"))
    COMPENSATION_CHOICES = (("comp_time", "调休"), ("pay", "加班费"), ("none", "无补偿"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="overtimes")
    overtime_type = models.CharField("加班类型", max_length=20, choices=TYPE_CHOICES)
    start_time = models.DateTimeField("开始时间")
    end_time = models.DateTimeField("结束时间")
    hours = models.FloatField("加班时长(小时)", default=0)
    reason = models.TextField("加班原因")
    compensation = models.CharField("补偿方式", max_length=20, choices=COMPENSATION_CHOICES, default="comp_time")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    attachments = models.FileField("附件", upload_to="overtimes/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "加班申请"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.overtime_type} - {self.hours}h"


class Leave(models.Model):
    TYPE_CHOICES = (
        ("annual", "年假"), ("sick", "病假"), ("personal", "事假"),
        ("marriage", "婚假"), ("maternity", "产假"), ("paternity", "陪产假"),
        ("bereavement", "丧假"), ("compensatory", "调休"), ("other", "其他"),
    )
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已通过"), ("rejected", "已驳回"), ("cancelled", "已取消"))

    employee = models.ForeignKey(Employee, verbose_name="申请人", on_delete=models.CASCADE, related_name="leaves")
    leave_type = models.CharField("请假类型", max_length=20, choices=TYPE_CHOICES)
    start_date = models.DateField("开始日期")
    end_date = models.DateField("结束日期")
    start_time = models.TimeField("开始时间", blank=True, null=True)
    end_time = models.TimeField("结束时间", blank=True, null=True)
    duration = models.FloatField("请假时长(天)", default=0)
    reason = models.TextField("请假事由")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="审批人", on_delete=models.SET_NULL, null=True, blank=True)
    approval_comment = models.TextField("审批意见", blank=True, default="")
    attachments = models.FileField("附件", upload_to="leaves/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "请假申请"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.get_leave_type_display()}"

    @property
    def days(self):
        return (self.end_date - self.start_date).days + 1


class LeaveQuota(models.Model):
    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="leave_quotas")
    year = models.IntegerField("年份")
    leave_type = models.CharField("假期类型", max_length=20, choices=Leave.TYPE_CHOICES)
    total_days = models.FloatField("总天数", default=0)
    used_days = models.FloatField("已用天数", default=0)
    remaining_days = models.FloatField("剩余天数", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "假期额度"
        verbose_name_plural = verbose_name
        unique_together = ("employee", "year", "leave_type")

    def __str__(self):
        return f"{self.employee.real_name} - {self.year} - {self.get_leave_type_display()}"


class Training(models.Model):
    TYPE_CHOICES = (("internal", "内部培训"), ("external", "外部培训"), ("online", "在线培训"), ("seminar", "研讨会"))
    STATUS_CHOICES = (("planned", "计划中"), ("ongoing", "进行中"), ("completed", "已完成"), ("cancelled", "已取消"))

    name = models.CharField("培训名称", max_length=200)
    training_type = models.CharField("培训类型", max_length=20, choices=TYPE_CHOICES)
    instructor = models.CharField("讲师", max_length=100, blank=True, default="")
    instructor_type = models.CharField("讲师类型", max_length=20, choices=(("internal", "内部"), ("external", "外部")), default="internal")
    start_time = models.DateTimeField("开始时间")
    end_time = models.DateTimeField("结束时间")
    location = models.CharField("地点", max_length=200, blank=True, default="")
    max_participants = models.IntegerField("最大人数", default=50)
    cost = models.DecimalField("培训费用", max_digits=10, decimal_places=2, default=0)
    description = models.TextField("培训描述", blank=True, default="")
    materials = models.FileField("培训资料", upload_to="trainings/", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="planned")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="创建人", on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "培训管理"
        verbose_name_plural = verbose_name
        ordering = ["-start_time"]

    def __str__(self):
        return self.name


class TrainingRecord(models.Model):
    training = models.ForeignKey(Training, verbose_name="培训", on_delete=models.CASCADE, related_name="records")
    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="training_records")
    is_signed = models.BooleanField("已签到", default=False)
    signed_at = models.DateTimeField("签到时间", blank=True, null=True)
    score = models.FloatField("考核成绩", blank=True, null=True)
    feedback = models.TextField("培训反馈", blank=True, default="")
    rating = models.IntegerField("评分(1-5)", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "培训记录"
        verbose_name_plural = verbose_name
        unique_together = ("training", "employee")

    def __str__(self):
        return f"{self.employee.real_name} - {self.training.name}"


class Salary(models.Model):
    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="salaries")
    year = models.IntegerField("年份")
    month = models.IntegerField("月份")
    base_salary = models.DecimalField("基本工资", max_digits=10, decimal_places=2, default=0)
    performance_salary = models.DecimalField("绩效工资", max_digits=10, decimal_places=2, default=0)
    allowance = models.DecimalField("补贴", max_digits=10, decimal_places=2, default=0, help_text="餐补/交通补/通讯补等")
    overtime_pay = models.DecimalField("加班费", max_digits=10, decimal_places=2, default=0)
    bonus = models.DecimalField("奖金", max_digits=10, decimal_places=2, default=0)
    deduction = models.DecimalField("扣款", max_digits=10, decimal_places=2, default=0)
    social_security = models.DecimalField("社保(个人)", max_digits=10, decimal_places=2, default=0)
    housing_fund = models.DecimalField("公积金(个人)", max_digits=10, decimal_places=2, default=0)
    income_tax = models.DecimalField("个人所得税", max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField("实发工资", max_digits=10, decimal_places=2, default=0)
    status = models.CharField("状态", max_length=20, choices=(("draft", "草稿"), ("confirmed", "已确认"), ("paid", "已发放")), default="draft")
    payment_date = models.DateField("发放日期", blank=True, null=True)
    notes = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "薪资记录"
        verbose_name_plural = verbose_name
        unique_together = ("employee", "year", "month")
        ordering = ["-year", "-month"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.year}年{self.month}月"

    def save(self, *args, **kwargs):
        gross = self.base_salary + self.performance_salary + self.allowance + self.overtime_pay + self.bonus
        deductions = self.social_security + self.housing_fund + self.income_tax + self.deduction
        self.net_salary = gross - deductions
        super().save(*args, **kwargs)


class Performance(models.Model):
    GRADE_CHOICES = (("S", "S - 卓越"), ("A", "A - 优秀"), ("B", "B - 良好"), ("C", "C - 合格"), ("D", "D - 待改进"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="performances")
    period = models.CharField("考核周期", max_length=20, help_text="如: 2024-Q1, 2024-H1")
    grade = models.CharField("评级", max_length=5, choices=GRADE_CHOICES)
    score = models.FloatField("评分", default=0)
    kpi_items = models.JSONField("KPI明细", blank=True, null=True)
    self_evaluation = models.TextField("自评", blank=True, default="")
    manager_evaluation = models.TextField("主管评价", blank=True, default="")
    goals = models.TextField("考核目标", blank=True, default="")
    improvement_plan = models.TextField("改进计划", blank=True, default="")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="考核人", on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField("状态", max_length=20, choices=(("draft", "草稿"), ("self_eval", "自评中"), ("manager_eval", "主管评价中"), ("confirmed", "已确认")), default="draft")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "绩效考核"
        verbose_name_plural = verbose_name
        unique_together = ("employee", "period")
        ordering = ["-period"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.period} ({self.grade})"


class EmployeeTransfer(models.Model):
    TYPE_CHOICES = (("transfer", "调岗"), ("promotion", "晋升"), ("demotion", "降职"), ("resignation", "离职"))
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已通过"), ("rejected", "已驳回"))

    employee = models.ForeignKey(Employee, verbose_name="员工", on_delete=models.CASCADE, related_name="transfers")
    transfer_type = models.CharField("异动类型", max_length=20, choices=TYPE_CHOICES)
    old_department = models.ForeignKey("organization.Department", verbose_name="原部门", on_delete=models.SET_NULL, null=True, blank=True, related_name="old_transfer_set")
    new_department = models.ForeignKey("organization.Department", verbose_name="新部门", on_delete=models.SET_NULL, null=True, related_name="new_transfer_set")
    old_position = models.ForeignKey("organization.Position", verbose_name="原岗位", on_delete=models.SET_NULL, null=True, blank=True, related_name="old_pos_transfer_set")
    new_position = models.ForeignKey("organization.Position", verbose_name="新岗位", on_delete=models.SET_NULL, null=True, related_name="new_pos_transfer_set")
    old_salary = models.DecimalField("原薪资", max_digits=10, decimal_places=2, blank=True, null=True)
    new_salary = models.DecimalField("新薪资", max_digits=10, decimal_places=2, blank=True, null=True)
    reason = models.TextField("异动原因")
    effective_date = models.DateField("生效日期")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "员工异动"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee.real_name} - {self.get_transfer_type_display()}"
