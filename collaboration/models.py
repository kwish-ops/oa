from django.db import models
from django.conf import settings


class Task(models.Model):
    PRIORITY_CHOICES = (("low", "低"), ("medium", "中"), ("high", "高"), ("urgent", "紧急"))
    STATUS_CHOICES = (
        ("todo", "待处理"), ("in_progress", "进行中"),
        ("review", "待审核"), ("completed", "已完成"), ("cancelled", "已取消"),
    )
    TYPE_CHOICES = (("task", "任务"), ("bug", "缺陷"), ("feature", "需求"), ("improvement", "优化"))

    title = models.CharField("任务标题", max_length=200)
    description = models.TextField("任务描述", blank=True, default="")
    task_type = models.CharField("任务类型", max_length=20, choices=TYPE_CHOICES, default="task")
    parent = models.ForeignKey("self", verbose_name="父任务", on_delete=models.CASCADE, blank=True, null=True, related_name="subtasks")
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="创建人", on_delete=models.SET_NULL, null=True, blank=True, related_name="created_tasks")
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="负责人", on_delete=models.CASCADE, related_name="assigned_tasks")
    collaborators = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name="协作人", related_name="collaborated_tasks", blank=True)
    watchers = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name="关注者", related_name="watched_tasks", blank=True)
    department = models.ForeignKey("organization.Department", verbose_name="所属部门", on_delete=models.SET_NULL, blank=True, null=True, related_name="tasks")
    priority = models.CharField("优先级", max_length=20, choices=PRIORITY_CHOICES, default="medium")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="todo")
    start_date = models.DateField("开始日期", blank=True, null=True)
    due_date = models.DateField("截止日期", blank=True, null=True)
    completed_at = models.DateTimeField("完成时间", blank=True, null=True)
    progress = models.IntegerField("进度", default=0)
    estimated_hours = models.FloatField("预计工时", default=0)
    actual_hours = models.FloatField("实际工时", default=0)
    tags = models.CharField("标签", max_length=200, blank=True, default="")
    attachments = models.FileField("附件", upload_to="tasks/", blank=True, null=True)
    sort = models.IntegerField("排序", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "任务管理"
        verbose_name_plural = verbose_name
        ordering = ["sort", "-priority", "-created_at"]

    def __str__(self):
        return self.title

    @property
    def subtask_count(self):
        return self.subtasks.count()


class TaskComment(models.Model):
    task = models.ForeignKey(Task, verbose_name="任务", on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="评论人", on_delete=models.CASCADE, related_name="task_comments")
    parent = models.ForeignKey("self", verbose_name="父评论", on_delete=models.CASCADE, null=True, blank=True)
    content = models.TextField("评论内容")
    attachments = models.FileField("附件", upload_to="task_comments/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "任务评论"
        verbose_name_plural = verbose_name
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.user} - {self.task}"


class TaskLog(models.Model):
    task = models.ForeignKey(Task, verbose_name="任务", on_delete=models.CASCADE, related_name="logs")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="操作人", on_delete=models.CASCADE, related_name="task_logs")
    action = models.CharField("操作", max_length=100)
    field_name = models.CharField("字段", max_length=50, blank=True, default="")
    old_value = models.CharField("旧值", max_length=500, blank=True, default="")
    new_value = models.CharField("新值", max_length=500, blank=True, default="")
    content = models.TextField("内容", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "任务日志"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]


class CalendarEvent(models.Model):
    TYPE_CHOICES = (("personal", "个人日程"), ("meeting", "会议"), ("task", "任务"), ("reminder", "提醒"), ("leave", "请假"), ("other", "其他"))
    COLOR_CHOICES = (("blue", "蓝色"), ("green", "绿色"), ("orange", "橙色"), ("red", "红色"), ("purple", "紫色"), ("gray", "灰色"))

    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="所属人", on_delete=models.CASCADE, related_name="calendar_events")
    title = models.CharField("日程标题", max_length=200)
    description = models.TextField("日程内容", blank=True, default="")
    event_type = models.CharField("类型", max_length=20, choices=TYPE_CHOICES, default="personal")
    color = models.CharField("颜色", max_length=20, choices=COLOR_CHOICES, default="blue")
    start_at = models.DateTimeField("开始时间")
    end_at = models.DateTimeField("结束时间")
    is_all_day = models.BooleanField("全天", default=False)
    location = models.CharField("地点", max_length=200, blank=True, default="")
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name="参与人", related_name="participated_events", blank=True)
    repeat_type = models.CharField("重复", max_length=20, choices=(("none", "不重复"), ("daily", "每天"), ("weekly", "每周"), ("monthly", "每月")), default="none")
    repeat_end_date = models.DateField("重复截止", blank=True, null=True)
    reminder_minutes = models.IntegerField("提前提醒(分钟)", default=15)
    is_public = models.BooleanField("团队可见", default=False)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "日程管理"
        verbose_name_plural = verbose_name
        ordering = ["-start_at"]

    def __str__(self):
        return f"{self.title} ({self.start_at})"


class MessageTemplate(models.Model):
    CATEGORY_CHOICES = (("system", "系统"), ("approval", "审批"), ("task", "任务"), ("meeting", "会议"), ("hr", "人事"), ("finance", "财务"))

    name = models.CharField("模板名称", max_length=100)
    category = models.CharField("分类", max_length=20, choices=CATEGORY_CHOICES)
    title = models.CharField("消息标题", max_length=200)
    content = models.TextField("消息内容", help_text="支持变量：{user}, {title}, {date}, {time}")
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "消息模板"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class Message(models.Model):
    TYPE_CHOICES = (("system", "系统消息"), ("task", "任务通知"), ("approval", "审批通知"), ("meeting", "会议提醒"), ("hr", "人事通知"), ("custom", "自定义"))

    sender = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="发送人", on_delete=models.SET_NULL, null=True, blank=True, related_name="sent_messages")
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="接收人", on_delete=models.CASCADE, related_name="received_messages")
    template = models.ForeignKey(MessageTemplate, verbose_name="消息模板", on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField("标题", max_length=200)
    content = models.TextField("内容")
    message_type = models.CharField("消息类型", max_length=20, choices=TYPE_CHOICES, default="system")
    is_read = models.BooleanField("已读", default=False)
    read_at = models.DateTimeField("阅读时间", blank=True, null=True)
    is_withdrawn = models.BooleanField("已撤回", default=False)
    related_object_type = models.CharField("关联对象类型", max_length=50, blank=True, default="")
    related_object_id = models.IntegerField("关联对象ID", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "内部消息"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.receiver} - {self.title}"


class WorkLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="员工", on_delete=models.CASCADE, related_name="work_logs")
    date = models.DateField("日期")
    content = models.TextField("工作内容")
    completed_items = models.TextField("完成事项", blank=True, default="")
    tomorrow_plan = models.TextField("明日计划", blank=True, default="")
    issues = models.TextField("问题与建议", blank=True, default="")
    hours_worked = models.FloatField("工作时长(小时)", default=8)
    mood = models.CharField("心情", max_length=20, choices=(("happy", "开心"), ("normal", "一般"), ("tired", "疲惫")), blank=True, default="")
    share_scope = models.CharField("分享范围", max_length=20, choices=(("self", "仅自己"), ("manager", "仅主管"), ("department", "部门"), ("all", "全员")), default="manager")
    manager_rating = models.IntegerField("主管评分(1-5)", blank=True, null=True)
    manager_comment = models.TextField("主管评价", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "工作日志"
        verbose_name_plural = verbose_name
        unique_together = ("user", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.user} - {self.date}"


class WeeklyReport(models.Model):
    TYPE_CHOICES = (("weekly", "周报"), ("monthly", "月报"), ("quarterly", "季报"), ("summary", "年度总结"))

    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="员工", on_delete=models.CASCADE, related_name="weekly_reports")
    report_type = models.CharField("报告类型", max_length=20, choices=TYPE_CHOICES, default="weekly")
    period = models.CharField("周期", max_length=20, help_text="如: 2024-W01, 2024-M01")
    work_summary = models.TextField("工作总结")
    achievements = models.TextField("工作成果", blank=True, default="")
    next_plan = models.TextField("下步计划", blank=True, default="")
    issues = models.TextField("问题反馈", blank=True, default="")
    suggestions = models.TextField("建议", blank=True, default="")
    hours_total = models.FloatField("本周总工时", default=0)
    attachments = models.FileField("附件", upload_to="reports/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "周报月报"
        verbose_name_plural = verbose_name
        unique_together = ("user", "report_type", "period")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.get_report_type_display()} - {self.period}"
