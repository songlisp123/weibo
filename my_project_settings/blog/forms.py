from django import forms
from .models import Post , Comment , PostMedia
from taggit.forms import TagWidget
from taggit.models import Tag

class NewPost(forms.ModelForm):
    #创建多种选择标签#
    tags = forms.ModelMultipleChoiceField(
        queryset = Tag.objects.all(),
        widget = forms.CheckboxSelectMultiple,
        required = False,
        label = '选择您的标签'
    )
    class Meta:
        model = Post
        fields = ['title','body','tags']

class UpdatePost(forms.ModelForm):
    """创建更新帖子"""
    #创建多种选择标签#
    tags = forms.ModelMultipleChoiceField(
        queryset = Tag.objects.all(),
        widget = forms.CheckboxSelectMultiple,
        required = False,
        label = '选择您的标签'
    )
    class Meta:
        model = Post
        fields = ['title','body','tags']

class EmailPostForms(forms.Form):
    name = forms.CharField(max_length=50,label='用户名称')
    email = forms.EmailField(label='qq邮箱')
    to = forms.EmailField(label='发送至')
    comment = forms.CharField(
        required=False,
        widget=forms.Textarea,
        label='附言'
    )

class CommentForm(forms.ModelForm):
    """创建评论表单"""
    class Meta:
        model = Comment
        fields = ['body']

class MediaForm(forms.Form):
    """媒体文件的表单"""
    image = forms.ImageField(required=False)
    
    


