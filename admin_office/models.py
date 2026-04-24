from django.db import models
from django.conf import settings


class Announcement(models.Model):
    STATUS_CHOICES = (("draft", "草稿"), ("published", "已发布"), ("archived", "已归档"))
    PRIORITY_CHOICES = (("low", "低"), ("normal", "普通"), ("high", "高"), ("urgent", "紧急"))
    VISIBILITY_CHOICES = (("all", "全员可见"), ("department", "指定部门"), ("user", "指定人员"))

    title = models.CharField("标题", max_length=200)
    content = models.TextField("内容")
    priority = models.CharField("优先级", max_length=20, choices=PRIORITY_CHOICES, default="normal")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="draft")
    visibility = models.CharField("可见范围", max_length=20, choices=VISIBILITY_CHOICES, default="all")
    visible_departments = models.ManyToManyField("organization.Department", verbose_name="指定部门", blank=True, related_name="visible_announcements")
    visible_users = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name="指定人员", blank=True, related_name="visible_announcements")
    publisher = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="发布人", on_delete=models.SET_NULL, null=True, related_name="published_announcements")
    publish_at = models.DateTimeField("发布时间", blank=True, null=True)
    expire_at = models.DateTimeField("失效时间", blank=True, null=True)
    is_pinned = models.BooleanField("置顶", default=False)
    cover_image = models.ImageField("封面图", upload_to="announcements/", blank=True, null=True)
    attachments = models.FileField("附件", upload_to="announcements/", blank=True, null=True)
    view_count = models.IntegerField("浏览次数", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "公告通知"
        verbose_name_plural = verbose_name
        ordering = ["-is_pinned", "-publish_at"]

    def __str__(self):
        return self.title


class AnnouncementRead(models.Model):
    announcement = models.ForeignKey(Announcement, verbose_name="公告", on_delete=models.CASCADE, related_name="read_records")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="用户", on_delete=models.CASCADE)
    is_read = models.BooleanField("已读", default=True)
    read_count = models.IntegerField("阅读次数", default=1)
    last_read_at = models.DateTimeField("最后阅读时间", auto_now=True)
    created_at = models.DateTimeField("首次阅读时间", auto_now_add=True)

    class Meta:
        verbose_name = "公告阅读"
        verbose_name_plural = verbose_name
        unique_together = ("announcement", "user")

    def __str__(self):
        return f"{self.announcement.title} - {self.user.username}"


class Schedule(models.Model):
    TYPE_CHOICES = (("personal", "个人日程"), ("meeting", "会议"), ("task", "任务"), ("reminder", "提醒"), ("other", "其他"))
    COLOR_CHOICES = (
        ("blue", "蓝色"), ("green", "绿色"), ("orange", "橙色"),
        ("red", "红色"), ("purple", "紫色"), ("gray", "灰色"),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="所属人", on_delete=models.CASCADE, related_name="schedules")
    title = models.CharField("日程标题", max_length=200)
    description = models.TextField("日程内容", blank=True, default="")
    schedule_type = models.CharField("类型", max_length=20, choices=TYPE_CHOICES, default="personal")
    color = models.CharField("颜色", max_length=20, choices=COLOR_CHOICES, default="blue")
    start_at = models.DateTimeField("开始时间")
    end_at = models.DateTimeField("结束时间")
    is_all_day = models.BooleanField("全天日程", default=False)
    location = models.CharField("地点", max_length=200, blank=True, default="")
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name="参与人", blank=True, related_name="participant_schedules")
    reminder_minutes = models.IntegerField("提前提醒(分钟)", default=30)
    is_public = models.BooleanField("公开", default=False)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "日程管理"
        verbose_name_plural = verbose_name
        ordering = ["-start_at"]

    def __str__(self):
        return f"{self.title} ({self.start_at})"


class MeetingRoom(models.Model):
    name = models.CharField("会议室名称", max_length=100, unique=True)
    code = models.CharField("会议室编码", max_length=50, unique=True, blank=True)
    location = models.CharField("位置", max_length=100, blank=True, default="")
    floor = models.CharField("楼层", max_length=20, blank=True, default="")
    capacity = models.IntegerField("容纳人数", default=10)
    area = models.DecimalField("面积(㎡)", max_digits=8, decimal_places=2, blank=True, null=True)
    equipment = models.TextField("设备配置", blank=True, default="")
    photos = models.ImageField("照片", upload_to="meeting_rooms/", blank=True, null=True)
    is_available = models.BooleanField("可用状态", default=True)
    requires_approval = models.BooleanField("需要审批", default=False)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "会议室"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.name} ({self.capacity}人)"


class Meeting(models.Model):
    STATUS_CHOICES = (("scheduled", "已预约"), ("ongoing", "进行中"), ("completed", "已完成"), ("cancelled", "已取消"))
    TYPE_CHOICES = (("regular", "常规会议"), ("video", "视频会议"), ("training", "培训"), ("review", "评审"), ("other", "其他"))
    REPEAT_CHOICES = (("none", "不重复"), ("daily", "每天"), ("weekly", "每周"), ("monthly", "每月"))

    title = models.CharField("会议主题", max_length=200)
    meeting_type = models.CharField("会议类型", max_length=20, choices=TYPE_CHOICES, default="regular")
    room = models.ForeignKey(MeetingRoom, verbose_name="会议室", on_delete=models.PROTECT, related_name="meetings")
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="主持人", on_delete=models.SET_NULL, null=True, related_name="organized_meetings_set")
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name="参会人员", related_name="participated_meetings_set", blank=True)
    start_time = models.DateTimeField("开始时间")
    end_time = models.DateTimeField("结束时间")
    is_repeat = models.CharField("重复", max_length=20, choices=REPEAT_CHOICES, default="none")
    repeat_until = models.DateField("重复截止", blank=True, null=True)
    description = models.TextField("会议内容", blank=True, default="")
    agenda = models.TextField("会议议程", blank=True, default="")
    materials = models.FileField("会议材料", upload_to="meetings/", blank=True, null=True)
    minutes = models.TextField("会议纪要", blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="scheduled")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "会议管理"
        verbose_name_plural = verbose_name
        ordering = ["-start_time"]

    def __str__(self):
        return f"{self.title} ({self.start_time})"


class MeetingSignIn(models.Model):
    meeting = models.ForeignKey(Meeting, verbose_name="会议", on_delete=models.CASCADE, related_name="sign_ins")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="签到人", on_delete=models.CASCADE)
    signed_at = models.DateTimeField("签到时间", auto_now_add=True)

    class Meta:
        verbose_name = "会议签到"
        verbose_name_plural = verbose_name
        unique_together = ("meeting", "user")

    def __str__(self):
        return f"{self.meeting.title} - {self.user.username}"


class Seal(models.Model):
    TYPE_CHOICES = (("official", "公章"), ("contract", "合同章"), ("finance", "财务章"), ("legal", "法人章"), ("invoice", "发票章"), ("department", "部门章"))
    STATUS_CHOICES = (("available", "可用"), ("in_use", "使用中"), ("maintenance", "维修中"), ("lost", "遗失"))

    name = models.CharField("印章名称", max_length=100)
    seal_type = models.CharField("印章类型", max_length=20, choices=TYPE_CHOICES)
    code = models.CharField("印章编码", max_length=50, unique=True, blank=True)
    keeper = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="保管人", on_delete=models.SET_NULL, null=True, related_name="kept_seals")
    department = models.ForeignKey("organization.Department", verbose_name="所属部门", on_delete=models.SET_NULL, blank=True, null=True)
    photo = models.ImageField("印章照片", upload_to="seals/", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="available")
    remark = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "印章管理"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.name} ({self.get_seal_type_display()})"


class SealUsage(models.Model):
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已审批"), ("rejected", "已驳回"), ("using", "使用中"), ("returned", "已归还"))
    USAGE_TYPE_CHOICES = (("take_out", "外带"), ("on_site", "现场使用"))

    seal = models.ForeignKey(Seal, verbose_name="印章", on_delete=models.PROTECT, related_name="usage_records")
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="申请人", on_delete=models.CASCADE, related_name="seal_usages")
    usage_type = models.CharField("使用方式", max_length=20, choices=USAGE_TYPE_CHOICES, default="on_site")
    reason = models.TextField("用章事由")
    document_name = models.CharField("用章文件", max_length=200)
    document_count = models.IntegerField("文件份数", default=1)
    start_time = models.DateTimeField("预计开始时间")
    end_time = models.DateTimeField("预计归还时间")
    actual_return_time = models.DateTimeField("实际归还时间", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    attachments = models.FileField("文件附件", upload_to="seal_usages/", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "印章使用"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.seal.name} - {self.applicant.username}"


class Visitor(models.Model):
    STATUS_CHOICES = (("pending", "待确认"), ("confirmed", "已确认"), ("arrived", "已到访"), ("left", "已离开"), ("cancelled", "已取消"))

    name = models.CharField("访客姓名", max_length=50)
    phone = models.CharField("联系电话", max_length=11)
    company = models.CharField("来访单位", max_length=100, blank=True, default="")
    id_card = models.CharField("身份证号", max_length=18, blank=True, default="")
    visit_reason = models.TextField("来访事由", blank=True, default="")
    visit_time = models.DateTimeField("预约到访时间")
    leave_time = models.DateTimeField("预约离开时间", blank=True, null=True)
    actual_arrive = models.DateTimeField("实际到达时间", blank=True, null=True)
    actual_leave = models.DateTimeField("实际离开时间", blank=True, null=True)
    host = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="受访人", on_delete=models.CASCADE, related_name="visitors")
    visitor_count = models.IntegerField("随行人数", default=1)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    remarks = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "访客登记"
        verbose_name_plural = verbose_name
        ordering = ["-visit_time"]

    def __str__(self):
        return f"{self.name} - {self.visit_time}"


class DutySchedule(models.Model):
    SHIFT_CHOICES = (("morning", "早班"), ("afternoon", "中班"), ("night", "晚班"), ("full_day", "全天"))

    date = models.DateField("值班日期")
    shift = models.CharField("班次", max_length=20, choices=SHIFT_CHOICES, default="full_day")
    duty_person = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="值班人", on_delete=models.CASCADE, related_name="duties")
    backup_person = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="备班人", on_delete=models.SET_NULL, blank=True, null=True, related_name="backup_duties")
    contact_phone = models.CharField("联系电话", max_length=11, blank=True, default="")
    notes = models.TextField("值班要求", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "值班安排"
        verbose_name_plural = verbose_name
        unique_together = ("date", "shift", "duty_person")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.date} {self.get_shift_display()} - {self.duty_person}"


class OfficeSupplyCategory(models.Model):
    name = models.CharField("分类名称", max_length=50, unique=True)
    parent = models.ForeignKey("self", verbose_name="上级分类", on_delete=models.CASCADE, blank=True, null=True, related_name="children")
    description = models.TextField("描述", blank=True, default="")

    class Meta:
        verbose_name = "用品分类"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class OfficeSupply(models.Model):
    STATUS_CHOICES = (("in_stock", "在库"), ("out_of_stock", "缺货"), ("discontinued", "停用"))

    name = models.CharField("物品名称", max_length=100)
    category = models.ForeignKey(OfficeSupplyCategory, verbose_name="分类", on_delete=models.SET_NULL, blank=True, null=True, related_name="supplies")
    code = models.CharField("物品编码", max_length=50, unique=True, blank=True)
    specification = models.CharField("规格", max_length=100, blank=True, default="")
    unit = models.CharField("单位", max_length=20, default="个")
    stock_quantity = models.IntegerField("库存数量", default=0)
    min_quantity = models.IntegerField("最低库存", default=10)
    price = models.DecimalField("单价", max_digits=10, decimal_places=2, default=0)
    supplier = models.CharField("供应商", max_length=100, blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="in_stock")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "办公用品"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.name} ({self.stock_quantity}{self.unit})"


class SupplyRequest(models.Model):
    STATUS_CHOICES = (("pending", "待审批"), ("approved", "已审批"), ("rejected", "已驳回"), ("completed", "已发放"))

    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="申请人", on_delete=models.CASCADE, related_name="supply_requests")
    items = models.ManyToManyField(OfficeSupply, verbose_name="物品", through="SupplyRequestItem", through_fields=("request", "supply"))
    reason = models.TextField("申领理由", blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "物品领用"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.applicant.username} - {self.created_at}"


class SupplyRequestItem(models.Model):
    request = models.ForeignKey(SupplyRequest, on_delete=models.CASCADE, related_name="request_items")
    supply = models.ForeignKey(OfficeSupply, on_delete=models.CASCADE, related_name="supply_requests")
    quantity = models.IntegerField("申领数量", default=1)
    actual_quantity = models.IntegerField("实发数量", default=0)

    class Meta:
        verbose_name = "领用明细"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.request} - {self.supply.name}"


class SupplyInventory(models.Model):
    supply = models.ForeignKey(OfficeSupply, verbose_name="物品", on_delete=models.CASCADE, related_name="inventory_records")
    change_type = models.CharField("变动类型", max_length=20, choices=(("in", "入库"), ("out", "出库"), ("return", "退库"), ("adjust", "调整")))
    quantity = models.IntegerField("数量")
    before_quantity = models.IntegerField("变动前库存")
    after_quantity = models.IntegerField("变动后库存")
    operator = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="操作人", on_delete=models.SET_NULL, null=True)
    reason = models.CharField("原因", max_length=200, blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "库存记录"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.supply.name} {self.get_change_type_display()} {self.quantity}"


class Asset(models.Model):
    STATUS_CHOICES = (("idle", "闲置"), ("in_use", "使用中"), ("maintenance", "维修中"), ("scrapped", "已报废"))
    SOURCE_CHOICES = (("purchase", "采购"), ("transfer", "调拨"), ("donation", "捐赠"), ("lease", "租赁"))

    name = models.CharField("资产名称", max_length=100)
    code = models.CharField("资产编号", max_length=50, unique=True)
    category = models.CharField("分类", max_length=50, blank=True, default="")
    specification = models.CharField("规格型号", max_length=100, blank=True, default="")
    brand = models.CharField("品牌", max_length=50, blank=True, default="")
    purchase_date = models.DateField("购买日期", blank=True, null=True)
    purchase_price = models.DecimalField("购买价格", max_digits=12, decimal_places=2, default=0)
    source = models.CharField("来源", max_length=20, choices=SOURCE_CHOICES, default="purchase")
    warranty_date = models.DateField("保修截止", blank=True, null=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="使用人", on_delete=models.SET_NULL, blank=True, null=True, related_name="assets")
    department = models.ForeignKey("organization.Department", verbose_name="所属部门", on_delete=models.SET_NULL, blank=True, null=True, related_name="asset_department_set")
    location = models.CharField("存放位置", max_length=100, blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="idle")
    photos = models.ImageField("照片", upload_to="assets/", blank=True, null=True)
    description = models.TextField("备注", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "资产"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class AssetTransfer(models.Model):
    asset = models.ForeignKey(Asset, verbose_name="资产", on_delete=models.CASCADE, related_name="transfers")
    from_user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="原使用人", on_delete=models.SET_NULL, null=True, blank=True, related_name="from_transfers")
    to_user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="新使用人", on_delete=models.CASCADE, related_name="to_transfers")
    reason = models.TextField("转交原因")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="操作人", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "资产转交"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.asset.name} 转交给 {self.to_user}"


class Archive(models.Model):
    CATEGORY_CHOICES = (
        ("contract", "合同档案"), ("admin", "行政档案"), ("hr", "人事档案"),
        ("finance", "财务档案"), ("project", "项目档案"), ("asset", "资产档案"),
        ("other", "其他"),
    )
    SECURITY_CHOICES = (("public", "公开"), ("internal", "内部"), ("confidential", "机密"))

    title = models.CharField("档案标题", max_length=200)
    category = models.CharField("分类", max_length=30, choices=CATEGORY_CHOICES)
    archive_no = models.CharField("档案编号", max_length=50, unique=True)
    description = models.TextField("内容简介", blank=True, default="")
    attachments = models.FileField("附件", upload_to="archives/", blank=True, null=True)
    security_level = models.CharField("密级", max_length=20, choices=SECURITY_CHOICES, default="internal")
    tags = models.CharField("标签", max_length=200, blank=True, default="")
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="创建人", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "档案管理"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.archive_no})"
