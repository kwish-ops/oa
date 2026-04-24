from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    GENDER_CHOICES = (("male", "男"), ("female", "女"))
    STATUS_CHOICES = (("active", "在职"), ("inactive", "离职"), ("disabled", "禁用"))

    phone = models.CharField("手机号", max_length=11, unique=True, blank=True, null=True)
    email = models.EmailField("邮箱", blank=True, null=True)
    avatar = models.ImageField("头像", upload_to="avatars/", blank=True, null=True)
    gender = models.CharField("性别", max_length=10, choices=GENDER_CHOICES, blank=True, default="")
    department = models.ForeignKey("organization.Department", verbose_name="部门", on_delete=models.SET_NULL, blank=True, null=True, related_name="user_department_set")
    position = models.ForeignKey("organization.Position", verbose_name="岗位", on_delete=models.SET_NULL, blank=True, null=True)
    employee_no = models.CharField("工号", max_length=50, unique=True, blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")
    direct_manager = models.ForeignKey("self", verbose_name="直属主管", on_delete=models.SET_NULL, blank=True, null=True, related_name="subordinates")
    join_date = models.DateField("入职日期", blank=True, null=True)
    wechat_id = models.CharField("企业微信ID", max_length=100, blank=True, default="")
    dingtalk_id = models.CharField("钉钉ID", max_length=100, blank=True, default="")
    last_login_ip = models.GenericIPAddressField("最后登录IP", blank=True, null=True)
    password_changed_at = models.DateTimeField("密码修改时间", blank=True, null=True)
    account_expires_at = models.DateTimeField("账号过期时间", blank=True, null=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "用户"
        verbose_name_plural = verbose_name
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.username} ({self.employee_no or ''})"

    @property
    def is_approved(self):
        return self.status == "active"

    def get_roles(self):
        return [ur.role for ur in self.userrole_set.all()]

    def has_role(self, role_code):
        return self.userrole_set.filter(role__code=role_code).exists()


class Role(models.Model):
    name = models.CharField("角色名称", max_length=50, unique=True)
    code = models.CharField("角色编码", max_length=50, unique=True)
    description = models.TextField("描述", blank=True, default="")
    permissions = models.ManyToManyField("auth.Permission", verbose_name="权限", blank=True)
    is_system = models.BooleanField("系统内置", default=False)
    sort = models.IntegerField("排序", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "角色"
        verbose_name_plural = verbose_name
        ordering = ["sort", "id"]

    def __str__(self):
        return self.name


class UserRole(models.Model):
    user = models.ForeignKey(User, verbose_name="用户", on_delete=models.CASCADE)
    role = models.ForeignKey(Role, verbose_name="角色", on_delete=models.CASCADE)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        unique_together = ("user", "role")
        verbose_name = "用户角色"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username} - {self.role.name}"


class LoginLog(models.Model):
    STATUS_CHOICES = (("success", "成功"), ("failed", "失败"))

    user = models.ForeignKey(User, verbose_name="用户", on_delete=models.SET_NULL, null=True, blank=True, related_name="login_logs")
    username = models.CharField("登录账号", max_length=150)
    ip_address = models.GenericIPAddressField("IP地址")
    browser = models.CharField("浏览器", max_length=200, blank=True, default="")
    os_platform = models.CharField("操作系统", max_length=200, blank=True, default="")
    device = models.CharField("设备类型", max_length=50, blank=True, default="")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="success")
    message = models.CharField("提示信息", max_length=200, blank=True, default="")
    created_at = models.DateTimeField("登录时间", auto_now_add=True)

    class Meta:
        verbose_name = "登录日志"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.username} - {self.ip_address} - {self.created_at}"


class DataPermission(models.Model):
    SCOPE_CHOICES = (
        ("all", "全部数据"),
        ("company", "本公司数据"),
        ("department", "本部门数据"),
        ("department_below", "本部门及以下数据"),
        ("self", "仅本人数据"),
        ("custom", "自定义部门"),
    )

    role = models.ForeignKey(Role, verbose_name="角色", on_delete=models.CASCADE)
    scope = models.CharField("数据范围", max_length=20, choices=SCOPE_CHOICES, default="self")
    custom_departments = models.ManyToManyField("organization.Department", verbose_name="自定义部门", blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "数据权限"
        verbose_name_plural = verbose_name
        unique_together = ("role",)

    def __str__(self):
        return f"{self.role.name} - {self.get_scope_display()}"


class UserPreference(models.Model):
    user = models.OneToOneField(User, verbose_name="用户", on_delete=models.CASCADE, related_name="preference")
    theme = models.CharField("主题", max_length=50, default="light")
    language = models.CharField("语言", max_length=20, default="zh-hans")
    notify_email = models.BooleanField("邮件通知", default=True)
    notify_sms = models.BooleanField("短信通知", default=False)
    notify_wechat = models.BooleanField("微信通知", default=True)
    notify_approval = models.BooleanField("审批提醒", default=True)
    notify_task = models.BooleanField("任务提醒", default=True)
    notify_meeting = models.BooleanField("会议提醒", default=True)
    default_page = models.CharField("默认首页", max_length=100, default="/admin/")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "用户设置"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username} 的设置"


class OperationLog(models.Model):
    user = models.ForeignKey(User, verbose_name="操作人", on_delete=models.SET_NULL, null=True, blank=True, related_name="operation_logs")
    action = models.CharField("操作动作", max_length=100)
    module = models.CharField("操作模块", max_length=100)
    content = models.TextField("操作内容", blank=True, default="")
    request_method = models.CharField("请求方法", max_length=10, blank=True, default="")
    request_url = models.CharField("请求地址", max_length=500, blank=True, default="")
    ip_address = models.GenericIPAddressField("IP地址", blank=True, null=True)
    user_agent = models.TextField("浏览器标识", blank=True, default="")
    execution_time = models.IntegerField("执行时间(ms)", default=0)
    created_at = models.DateTimeField("操作时间", auto_now_add=True)

    class Meta:
        verbose_name = "操作日志"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.action} - {self.created_at}"
