from django.db import models
from django.conf import settings


class ProcessCategory(models.Model):
    name = models.CharField("分类名称", max_length=50)
    code = models.CharField("分类编码", max_length=50, unique=True)
    icon = models.CharField("图标", max_length=50, blank=True, default="")
    sort = models.IntegerField("排序", default=0)
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "流程分类"
        verbose_name_plural = verbose_name
        ordering = ["sort"]

    def __str__(self):
        return self.name


class ProcessTemplate(models.Model):
    TYPE_CHOICES = (
        ("leave", "请假审批"), ("reimbursement", "报销审批"), ("contract", "合同审批"),
        ("purchase", "采购审批"), ("attendance", "考勤审批"), ("expense", "费用申请"),
        ("travel", "出差申请"), ("overtime", "加班申请"), ("resignation", "离职审批"),
        ("onboarding", "入职审批"), ("transfer", "调岗审批"), ("seal", "印章使用"),
        ("vehicle", "用车申请"), ("material", "物品领用"), ("custom", "自定义审批"),
    )
    STATUS_CHOICES = (("draft", "草稿"), ("active", "启用"), ("inactive", "停用"))
    URGENCY_CHOICES = (("normal", "普通"), ("urgent", "紧急"), ("emergency", "特急"))

    name = models.CharField("流程名称", max_length=100)
    category = models.ForeignKey(ProcessCategory, verbose_name="所属分类", on_delete=models.SET_NULL, null=True, blank=True, related_name="templates")
    code = models.CharField("流程编码", max_length=50, unique=True, blank=True)
    type = models.CharField("流程类型", max_length=30, choices=TYPE_CHOICES)
    description = models.TextField("流程说明", blank=True, default="")
    form_schema = models.JSONField("表单结构", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")
    icon = models.CharField("图标", max_length=50, blank=True, default="")
    allow_withdraw = models.BooleanField("允许撤回", default=True)
    allow_transfer = models.BooleanField("允许转交", default=True)
    allow_add_sign = models.BooleanField("允许加签", default=True)
    timeout_hours = models.IntegerField("超时提醒(小时)", default=24)
    auto_approve_hours = models.IntegerField("自动通过(小时)", default=0, help_text="0表示不自动通过")
    sort = models.IntegerField("排序", default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="创建人", on_delete=models.SET_NULL, null=True, related_name="created_templates")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "流程模板"
        verbose_name_plural = verbose_name
        ordering = ["sort", "id"]

    def __str__(self):
        return self.name


class ProcessNode(models.Model):
    NODE_TYPE_CHOICES = (
        ("start", "发起节点"), ("approval", "审批节点"), ("cc", "抄送节点"),
        ("condition", "条件分支"), ("counter_sign", "会签节点"), ("or_sign", "或签节点"),
        ("end", "结束节点"),
    )
    APPROVER_TYPE_CHOICES = (
        ("fixed", "指定人员"), ("manager", "部门主管"), ("role", "角色指定"),
        ("applicant", "发起人自选"), ("hr", "HR"), ("finance", "财务"),
        ("custom_fields", "表单内选人"),
    )

    template = models.ForeignKey(ProcessTemplate, verbose_name="流程模板", on_delete=models.CASCADE, related_name="nodes")
    node_name = models.CharField("节点名称", max_length=100)
    node_type = models.CharField("节点类型", max_length=30, choices=NODE_TYPE_CHOICES, default="approval")
    approver_type = models.CharField("审批人类型", max_length=30, choices=APPROVER_TYPE_CHOICES, blank=True, default="")
    approvers = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name="审批人", blank=True, related_name="approval_nodes")
    roles = models.ManyToManyField("users.Role", verbose_name="角色", blank=True, related_name="approval_nodes")
    sign_type = models.CharField("签署方式", max_length=20, choices=(("sequential", "依次审批"), ("simultaneous", "会签"), ("or", "或签")), default="sequential")
    required_count = models.IntegerField("或通过人数", default=1, help_text="或签时需要通过的人数")
    condition_field = models.CharField("条件字段", max_length=100, blank=True, default="")
    condition_value = models.CharField("条件值", max_length=200, blank=True, default="")
    timeout_hours = models.IntegerField("节点超时(小时)", default=0, help_text="0表示使用模板默认值")
    auto_skip = models.BooleanField("超时自动跳过", default=False)
    can_edit_form = models.BooleanField("可编辑表单", default=False)
    allow_reject = models.BooleanField("允许驳回", default=True)
    allow_transfer = models.BooleanField("允许转交", default=True)
    allow_add_sign = models.BooleanField("允许加签", default=True)
    sort = models.IntegerField("节点排序", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "流程节点"
        verbose_name_plural = verbose_name
        ordering = ["sort"]

    def __str__(self):
        return f"{self.template.name} - {self.node_name}"


class ProcessInstance(models.Model):
    STATUS_CHOICES = (
        ("draft", "草稿"), ("pending", "待审批"), ("approving", "审批中"),
        ("approved", "已通过"), ("rejected", "已驳回"), ("withdrawn", "已撤回"),
        ("cancelled", "已取消"),
    )
    URGENCY_CHOICES = (("normal", "普通"), ("urgent", "紧急"), ("emergency", "特急"))

    template = models.ForeignKey(ProcessTemplate, verbose_name="流程模板", on_delete=models.PROTECT, related_name="instances")
    title = models.CharField("标题", max_length=200)
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="申请人", on_delete=models.PROTECT, related_name="applied_processes")
    applicant_department = models.ForeignKey("organization.Department", verbose_name="申请人部门", on_delete=models.SET_NULL, null=True, blank=True)
    form_data = models.JSONField("表单数据", blank=True, null=True)
    attachments = models.FileField("附件", upload_to="approval_attachments/", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    urgency = models.CharField("紧急程度", max_length=20, choices=URGENCY_CHOICES, default="normal")
    current_node = models.ForeignKey(ProcessNode, verbose_name="当前节点", on_delete=models.SET_NULL, null=True, blank=True)
    business_type = models.CharField("业务类型", max_length=50, blank=True, default="")
    business_id = models.IntegerField("业务ID", blank=True, null=True)
    expected_finish = models.DateTimeField("预计完成时间", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)
    finished_at = models.DateTimeField("完成时间", blank=True, null=True)

    class Meta:
        verbose_name = "流程实例"
        verbose_name_plural = verbose_name
        ordering = ["-urgency", "-created_at"]

    def __str__(self):
        return self.title

    @property
    def duration_hours(self):
        if self.finished_at:
            delta = self.finished_at - self.created_at
            return round(delta.total_seconds() / 3600, 1)
        return round((self.updated_at - self.created_at).total_seconds() / 3600, 1)


class ApprovalRecord(models.Model):
    ACTION_CHOICES = (
        ("submit", "提交"), ("approve", "同意"), ("reject", "驳回"),
        ("transfer", "转交"), ("add_sign", "加签"), ("return", "退回"),
        ("withdraw", "撤回"), ("cancel", "取消"), ("cc", "抄送"),
    )

    process = models.ForeignKey(ProcessInstance, verbose_name="流程实例", on_delete=models.CASCADE, related_name="records")
    node = models.ForeignKey(ProcessNode, verbose_name="节点", on_delete=models.SET_NULL, null=True, blank=True)
    operator = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="操作人", on_delete=models.PROTECT)
    action = models.CharField("操作", max_length=20, choices=ACTION_CHOICES)
    comment = models.TextField("审批意见", blank=True, default="")
    attachments = models.FileField("附件", upload_to="approval_records/", blank=True, null=True)
    duration_minutes = models.IntegerField("处理时长(分钟)", default=0)
    created_at = models.DateTimeField("操作时间", auto_now_add=True)

    class Meta:
        verbose_name = "审批记录"
        verbose_name_plural = verbose_name
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.process.title} - {self.operator} - {self.get_action_display()}"


class ApprovalTask(models.Model):
    STATUS_CHOICES = (("pending", "待处理"), ("approved", "已同意"), ("rejected", "已驳回"), ("transferred", "已转交"), ("cancelled", "已取消"))

    process = models.ForeignKey(ProcessInstance, verbose_name="流程实例", on_delete=models.CASCADE, related_name="tasks")
    node = models.ForeignKey(ProcessNode, verbose_name="节点", on_delete=models.CASCADE, related_name="tasks")
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="处理人", on_delete=models.PROTECT, related_name="approval_tasks")
    delegated_from = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="委托人", on_delete=models.SET_NULL, null=True, blank=True, related_name="delegated_tasks")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    is_read = models.BooleanField("已读", default=False)
    due_time = models.DateTimeField("截止时间", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    handled_at = models.DateTimeField("处理时间", blank=True, null=True)

    class Meta:
        verbose_name = "审批任务"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.process.title} - {self.assignee} - {self.get_status_display()}"


class ApprovalDelegate(models.Model):
    STATUS_CHOICES = (("active", "生效中"), ("expired", "已过期"), ("cancelled", "已取消"))

    delegator = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="委托人", on_delete=models.CASCADE, related_name="delegator_set")
    delegatee = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="代理人", on_delete=models.CASCADE, related_name="delegatee_set")
    start_at = models.DateTimeField("开始时间")
    end_at = models.DateTimeField("结束时间")
    scope = models.CharField("代理范围", max_length=20, choices=(("all", "全部"), ("specific", "指定流程")), default="all")
    processes = models.ManyToManyField(ProcessTemplate, verbose_name="指定流程", blank=True)
    reason = models.TextField("代理原因", blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "审批代理"
        verbose_name_plural = verbose_name
        ordering = ["-start_at"]

    def __str__(self):
        return f"{self.delegator} 委托给 {self.delegatee}"


class ProcessCc(models.Model):
    process = models.ForeignKey(ProcessInstance, verbose_name="流程", on_delete=models.CASCADE, related_name="cc_records")
    cc_user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="抄送人", on_delete=models.CASCADE, related_name="cc_received")
    cc_from = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="抄送发起人", on_delete=models.CASCADE, related_name="cc_sent")
    created_at = models.DateTimeField("抄送时间", auto_now_add=True)
    is_read = models.BooleanField("已读", default=False)
    read_at = models.DateTimeField("阅读时间", blank=True, null=True)

    class Meta:
        verbose_name = "流程抄送"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.process.title} 抄送给 {self.cc_user}"
