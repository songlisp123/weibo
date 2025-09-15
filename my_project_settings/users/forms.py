from django import forms
from users.models import UserProfile
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class UserRegisterForm(UserCreationForm):
    """创建新用户时的表单"""
    email = forms.EmailField()
    class Meta:
        model = User
        fields = ["username","email","password1","password2"]


class UserupdateForm(forms.ModelForm):
    """创建视图函数"""
    email = forms.EmailField()
    class Meta:
        model = User
        fields = ["username",'email']

class ProfileUpdateForm(forms.ModelForm):
    """更新后的帖子"""
    class Meta:
        model = UserProfile
        fields = ["image"]
