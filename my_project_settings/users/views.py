from django.shortcuts import render , redirect
from .forms import UserRegisterForm , UserupdateForm , ProfileUpdateForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# Create your views here.
def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request,f"创建用户：{username}成功！")
            return redirect("login")
    
    else:
        form = UserRegisterForm()
        print("表单验证失败",form.errors)
    
    return render(
        request,
        "users/register.html",
        {
            "form":form
        }
    )


@login_required
def profile(request):
    """显示人物的信息"""
    if request.method == "POST":
        user_form = UserupdateForm(request.POST,instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user.userprofile
            )
        if user_form.is_valid and profile_form.is_valid:
            user_form.save()
            profile_form.save()
            messages.success(request,"信息已更新")
            return redirect("profile")
    else:
        user_form = UserupdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.userprofile)
    
    return render(
        request,
        "users/profile.html",
        {
            "user_form":user_form,
            "profile_form":profile_form
        }
    )
