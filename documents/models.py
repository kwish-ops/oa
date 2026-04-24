import os
from django.db import models
from django.conf import settings


class DocumentCategory(models.Model):
    name = models.CharField("分类名称", max_length=100)
    code = models.CharField("分类编码", max_length=50, unique=True, blank=True)
    parent = models.ForeignKey("self", verbose_name="上级分类", on_delete=models.CASCADE, blank=True, null=True, related_name="children")
    icon = models.CharField("图标", max_length=50, blank=True, default="")
    color = models.CharField("颜色", max_length=20, blank=True, default="")
    description = models.TextField("描述", blank=True, default="")
    sort = models.IntegerField("排序", default=0)
    is_active = models.BooleanField("是否启用", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "文档分类"
        verbose_name_plural = verbose_name
        ordering = ["sort"]

    def __str__(self):
        return self.name


class Document(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="上传人", on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_documents")
    category = models.ForeignKey(DocumentCategory, verbose_name="分类", on_delete=models.SET_NULL, null=True, blank=True, related_name="documents")
    title = models.CharField("文档标题", max_length=200)
    description = models.TextField("文档描述", blank=True, default="")
    file = models.FileField("文件", upload_to="documents/%Y/%m/")
    file_size = models.BigIntegerField("文件大小(字节)", default=0)
    file_type = models.CharField("文件类型", max_length=50, blank=True, default="")
    version = models.IntegerField("版本号", default=1)
    download_count = models.IntegerField("下载次数", default=0)
    view_count = models.IntegerField("浏览次数", default=0)
    is_public = models.BooleanField("公开", default=False)
    is_watermark = models.BooleanField("加水印", default=False)
    download_limit = models.IntegerField("下载次数限制", default=0, help_text="0为不限制")
    expire_at = models.DateTimeField("过期时间", blank=True, null=True)
    tags = models.CharField("标签", max_length=200, blank=True, default="")
    related_object_type = models.CharField("关联业务类型", max_length=50, blank=True, default="")
    related_object_id = models.IntegerField("关联业务ID", blank=True, null=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "文档"
        verbose_name_plural = verbose_name
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
            ext = os.path.splitext(self.file.name)[1].lower()
            self.file_type = ext
        super().save(*args, **kwargs)

    @property
    def file_name(self):
        return os.path.basename(self.file.name) if self.file else ""


class DocumentVersion(models.Model):
    document = models.ForeignKey(Document, verbose_name="文档", on_delete=models.CASCADE, related_name="versions")
    version = models.IntegerField("版本号")
    file = models.FileField("文件", upload_to="document_versions/%Y/%m/")
    file_size = models.BigIntegerField("文件大小(字节)", default=0)
    modifier = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="修改人", on_delete=models.SET_NULL, null=True, blank=True, related_name="modified_documents")
    change_log = models.TextField("修改说明", blank=True, default="")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "文档版本"
        verbose_name_plural = verbose_name
        ordering = ["-version"]

    def __str__(self):
        return f"{self.document.title} - V{self.version}"


class DocumentPermission(models.Model):
    PERMISSION_CHOICES = (("view", "查看"), ("download", "下载"), ("edit", "编辑"), ("delete", "删除"), ("share", "分享"))

    document = models.ForeignKey(Document, verbose_name="文档", on_delete=models.CASCADE, related_name="permissions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="用户", on_delete=models.CASCADE, blank=True, null=True, related_name="document_permissions")
    department = models.ForeignKey("organization.Department", verbose_name="部门", on_delete=models.SET_NULL, blank=True, null=True, related_name="document_permissions")
    permission = models.CharField("权限", max_length=20, choices=PERMISSION_CHOICES)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "文档权限"
        verbose_name_plural = verbose_name
        unique_together = ("document", "user", "permission")

    def __str__(self):
        target = self.user or self.department
        return f"{self.document.title} - {target} - {self.permission}"


class DocumentComment(models.Model):
    document = models.ForeignKey(Document, verbose_name="文档", on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="评论人", on_delete=models.CASCADE, related_name="document_comments")
    parent = models.ForeignKey("self", verbose_name="父评论", on_delete=models.CASCADE, null=True, blank=True)
    content = models.TextField("评论内容")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "文档评论"
        verbose_name_plural = verbose_name
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.user} - {self.document}"


class DocumentStar(models.Model):
    document = models.ForeignKey(Document, verbose_name="文档", on_delete=models.CASCADE, related_name="stars")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="用户", on_delete=models.CASCADE, related_name="starred_documents")
    created_at = models.DateTimeField("收藏时间", auto_now_add=True)

    class Meta:
        verbose_name = "文档收藏"
        verbose_name_plural = verbose_name
        unique_together = ("document", "user")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} 收藏 {self.document.title}"


class DocDownloadLog(models.Model):
    document = models.ForeignKey(Document, verbose_name="文档", on_delete=models.CASCADE, related_name="download_logs")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="下载人", on_delete=models.CASCADE, related_name="download_records")
    ip_address = models.GenericIPAddressField("IP地址", blank=True, null=True)
    created_at = models.DateTimeField("下载时间", auto_now_add=True)

    class Meta:
        verbose_name = "下载记录"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} 下载 {self.document.title}"


class DocumentTrash(models.Model):
    document = models.ForeignKey(Document, verbose_name="文档", on_delete=models.CASCADE, related_name="trash_records")
    deleted_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="删除人", on_delete=models.SET_NULL, null=True, related_name="deleted_documents")
    deleted_at = models.DateTimeField("删除时间", auto_now_add=True)
    expire_at = models.DateTimeField("自动清理时间")
    is_recovered = models.BooleanField("已恢复", default=False)

    class Meta:
        verbose_name = "回收站"
        verbose_name_plural = verbose_name
        ordering = ["-deleted_at"]

    def __str__(self):
        return f"{self.document.title} - 删除于 {self.deleted_at}"


class ShareLink(models.Model):
    document = models.ForeignKey(Document, verbose_name="文档", on_delete=models.CASCADE, related_name="share_links")
    code = models.CharField("分享码", max_length=50, unique=True)
    password = models.CharField("提取码", max_length=10, blank=True, default="")
    expire_at = models.DateTimeField("过期时间", blank=True, null=True)
    download_limit = models.IntegerField("下载次数限制", default=0, help_text="0为不限制")
    download_count = models.IntegerField("已下载次数", default=0)
    view_count = models.IntegerField("浏览次数", default=0)
    is_active = models.BooleanField("有效", default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="创建人", on_delete=models.SET_NULL, null=True, related_name="created_links")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "分享链接"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.document.title} - {self.code}"
