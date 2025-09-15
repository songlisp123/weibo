from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.timezone import localtime
from django.urls import reverse
from taggit.managers import TaggableManager

# Create your models here.
class Post(models.Model):
    """创建帖子对象"""
    #创建标签
    tags = TaggableManager()
    class Status(models.TextChoices):
        PUBLISHED = "PB","published"
        DRAFT = "DF","Draft"
        EDIT = "ED","Edit"
    author = models.ForeignKey(User,on_delete=models.CASCADE)
    #标题
    title = models.CharField(max_length=50)
    #创建对搜索引擎友好的片段
    slug = models.SlugField(max_length=50,unique=True)
    #发布时间
    published = models.DateTimeField(default=timezone.now)
    #更新时间
    updated = models.DateTimeField(auto_now=True)
    #帖子状态
    status = models.CharField(
        max_length=2,
        choices=Status,
        default=Status.DRAFT   
    )

    #帖子正文
    body = models.TextField() 

    #定义元数据
    class Meta:
        ordering = ["-published"]   #以默认创建帖子的时间排序
        #创建优化索引
        indexes = [
            models.Index(fields=['title']),
        ]

    def __str__(self):
        """返回标题"""
        return self.title
    
    def get_absolute_url(self):
        #更改时区设计
        local_published_datetime = self.published.astimezone(timezone.get_current_timezone())
        return reverse(
            "blog:post_detail",
            args=[
                local_published_datetime.year,
                local_published_datetime.month,
                local_published_datetime.day,
                self.slug
            ]
        )
    
class PostMedia(models.Model):
    """创造媒体文件"""
    class MediaType(models.TextChoices):
        IMAGE = 'image','Image'
        AUDIO = 'audio','Audio'
        VIDEO = 'video','Video'
    post = models.ForeignKey(Post,on_delete=models.CASCADE)
    file = models.FileField(upload_to='post_media/')
    media_type = models.CharField(max_length=10,choices=MediaType.choices)
    uploaded_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.media_type}:{self.file.name}"


class Comment(models.Model):
    """创建评论表单"""
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(User,on_delete=models.CASCADE)
    email = models.EmailField()
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created']
        indexes = [
            models.Index(fields=['-created'])
        ]

    def __str__(self):
        return f'由{self.author}在{self.post}评论'
    