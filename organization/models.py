from django.db import models


class Company(models.Model):
    STATUS_CHOICES = (("active", "营业"), ("cancelled", "注销"), ("revoked", "吊销"))

    name = models.CharField("公司名称", max_length=200)
    code = models.CharField("统一社会信用代码", max_length=18, unique=True)
    legal_person = models.CharField("法人代表", max_length=50)
    registered_capital = models.DecimalField("注册资本(万元)", max_digits=12, decimal_places=2, blank=True, null=True)
    address = models.TextField("注册地址", blank=True, default="")
    contact_phone = models.CharField("联系电话", max_length=20, blank=True, default="")
    logo = models.ImageField("公司Logo", upload_to="companies/", blank=True, null=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")
    description = models.TextField("公司简介", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "公司管理"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class BranchCompany(models.Model):
    company = models.ForeignKey(Company, verbose_name="所属公司", on_delete=models.CASCADE)
    name = models.CharField("分公司名称", max_length=200)
    code = models.CharField("分公司编码", max_length=50, unique=True, blank=True)
    address = models.TextField("地址", blank=True, default="")
    manager = models.CharField("负责人", max_length=50, blank=True, default="")
    contact_phone = models.CharField("联系电话", max_length=20, blank=True, default="")
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "分公司"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.company.name} - {self.name}"


class JobLevel(models.Model):
    name = models.CharField("职级名称", max_length=50, unique=True)
    code = models.CharField("职级编码", max_length=50, unique=True)
    level = models.IntegerField("级别", unique=True)
    salary_min = models.DecimalField("薪资下限", max_digits=10, decimal_places=2, blank=True, null=True)
    salary_max = models.DecimalField("薪资上限", max_digits=10, decimal_places=2, blank=True, null=True)
    description = models.TextField("职级描述", blank=True, default="")
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "职级体系"
        verbose_name_plural = verbose_name
        ordering = ["level"]

    def __str__(self):
        return f"{self.name} (L{self.level})"


class Department(models.Model):
    company = models.ForeignKey(Company, verbose_name="所属公司", on_delete=models.CASCADE, blank=True, null=True, related_name="departments")
    branch = models.ForeignKey(BranchCompany, verbose_name="所属分公司", on_delete=models.SET_NULL, blank=True, null=True, related_name="departments")
    name = models.CharField("部门名称", max_length=100)
    code = models.CharField("部门编码", max_length=50, unique=True, blank=True)
    parent = models.ForeignKey("self", verbose_name="上级部门", on_delete=models.CASCADE, blank=True, null=True, related_name="children")
    manager = models.ForeignKey("users.User", verbose_name="部门负责人", on_delete=models.SET_NULL, blank=True, null=True, related_name="managed_dept_set")
    cost_center = models.CharField("成本中心", max_length=50, blank=True, default="")
    order = models.IntegerField("排序", default=0)
    description = models.TextField("描述", blank=True, default="")
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "部门"
        verbose_name_plural = verbose_name
        ordering = ["order", "id"]

    def __str__(self):
        return self.name

    def get_children(self):
        return self.children.filter(is_active=True)

    def get_all_children(self):
        children = list(self.children.all())
        for child in children:
            children.extend(child.get_all_children())
        return children


class Position(models.Model):
    name = models.CharField("岗位名称", max_length=100)
    code = models.CharField("岗位编码", max_length=50, unique=True, blank=True)
    department = models.ForeignKey(Department, verbose_name="所属部门", on_delete=models.CASCADE)
    job_level = models.ForeignKey(JobLevel, verbose_name="职级", on_delete=models.SET_NULL, blank=True, null=True)
    level = models.IntegerField("岗位级别", default=1)
    headcount = models.IntegerField("编制人数", default=1)
    description = models.TextField("岗位职责", blank=True, default="")
    requirements = models.TextField("任职要求", blank=True, default="")
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "岗位"
        verbose_name_plural = verbose_name
        ordering = ["level", "id"]

    def __str__(self):
        return f"{self.department.name} - {self.name}"
