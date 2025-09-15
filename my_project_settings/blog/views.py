import itertools 
from django.shortcuts import render , redirect , get_object_or_404
from django.http.response import Http404
from .models import Post , PostMedia
from django.contrib.auth.decorators import login_required
from .forms import NewPost , UpdatePost , EmailPostForms ,CommentForm , MediaForm
from django.contrib  import messages
from django.utils.text import slugify
from django.urls import reverse
from django.utils import timezone
from django.core.paginator import EmptyPage , Paginator , PageNotAnInteger 
from django.core.mail import send_mail
from django.views.decorators.http import require_POST
from django.db import IntegrityError
from taggit.models import Tag
from django.db.models import Count

# Create your views here.

def post_list(request,tag_slug=None):
    """帖子主页"""
    posts_list = Post._default_manager.all()
    #每页显示三个帖子
    tag = None
    if tag_slug:
        tag = get_object_or_404(Tag,slug=tag_slug)
        posts_list = posts_list.filter(tags__in=[tag])
    paginator = Paginator(posts_list,3)
    page_number = request.GET.get('page',1)
    try:
        posts = paginator.page(page_number)
    except PageNotAnInteger:
        posts = paginator.page(1)       #如果输入的是字符串而不是整数，就会返回到主页
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)     #如果超过行数则会变成最后一页
    return render(
        request,
        "blog/post_list.html",
        {
            "posts":posts,
            'tag':tag
        }
    )

def post_detail(request,year,month,day,post):
    """帖子详情"""
    try:
        print(f"查找参数: year={year}, month={month}, day={day}, slug={post},title={post.title}")
        post = Post._default_manager.get(
            published__year=year,
            published__month=month,
            published__day=day,
            slug=post
            )
        post_media = post.postmedia_set.all()
        print(f"找到帖子: {post.title}")
        print(f"媒体文件URLs: {[media.file.url for media in post_media]}")
    except Post.DoesNotExist:
        raise Http404("未找到帖子")
    #列出所有活动的帖子
    comments = post.comments.filter(active=True)
    form = CommentForm()
    #列出所有帖子
    post_tags_ids = post.tags.values_list('id',flat=True)
    similar_posts = Post._default_manager.filter(
        tags__in=post_tags_ids
    ).exclude(id=post.id)
    similar_posts = similar_posts.annotate(same_tags=Count('tags')).order_by('-same_tags','-published')[:5]
    return render(
        request,
        "blog/post_detail.html",
        {
            "post":post,
            'post_media':post_media,
            'similar_posts':similar_posts,
            'comments':comments,
            'form':form
        }
    )

def user_posts(request,id):
    """检查用户的全部帖子"""
    try :
        posts = Post._default_manager.filter(author_id=id)
    except Post.DoesNotExist:
        return Http404("未找到您的帖子！")
    return render(
        request,
        "blog/user_posts.html",
        {
            "posts":posts
        }
    )

"""
@login_required
def newpost(request):
    if request.method == "POST":
        form = NewPost(request.POST)
        if form.is_valid():
            post = form.save(commit=False)  #暂时不存在数据库
            post.author = request.user
            post.published = timezone.now()
            #创建唯一性slug
            base_slug = slugify(post.title)
            slug = base_slug
            for i in itertools.count(1):
                if not Post._default_manager.filter(slug=slug).exists():
                    break
                slug = f"{base_slug}-{i}"
            post.slug = slug
            post.save()
            title = form.cleaned_data.get('title')
            messages.success(request,f"{title}帖子创建成功！")

            # 修改：重定向到帖子详情页
            return redirect('blog:post_detail',
                          year=post.published.year,
                          month=post.published.month,
                          day=post.published.day,
                          post=post.slug)
    else:
        form = NewPost()

    return render(
        request,
        "blog/create_post.html",
        {
            "form":form
        }
    )
"""
@login_required
def newpost(request):
    if request.method == "POST":
        form = NewPost(request.POST)
        m_form = MediaForm(request.POST)
        if form.is_valid():
            try:
                post = form.save(commit=False)
                post.author = request.user
                post.published = timezone.now()
                
                # 改进的 slug 生成逻辑
                base_slug = slugify(post.title) or 'post'  # 如果 slugify 返回空，使用默认值
                
                # 使用 while 循环确保 slug 唯一
                max_length = Post._meta.get_field('slug').max_length
                slug = base_slug[:max_length]
                counter = 1
                
                while True:
                    try:
                        # 检查是否已存在相同的 slug
                        if not Post._default_manager.filter(slug=slug).exists():
                            post.slug = slug
                            post.save()
                            break
                        # 如果存在，添加计数器并重试
                        counter_str = f'-{counter}'
                        slug = f'{base_slug[:max_length - len(counter_str)]}{counter_str}'
                        counter += 1
                    except IntegrityError:
                        counter += 1
                        continue
                post.tags.add(*form.cleaned_data['tags'])
                post.save()
                messages.success(request, f"帖子《{post.title}》创建成功！")
                return redirect('blog:post_detail',
                              year=post.published.year,
                              month=post.published.month,
                              day=post.published.day,
                              post=post.slug)
                              
            except IntegrityError as e:
                print(f"保存帖子时出错: {e}")
                messages.error(request, "创建帖子失败，请重试。")
        else:
            print("表单验证错误:", form.errors,m_form.errors)
            messages.error(request, "表单验证失败，请检查输入。")
    else:
        form = NewPost()
        m_form = MediaForm()
    return render(
        request,
        "blog/create_post.html",
        {
            "form": form,
            'm_form':m_form,
            'available_tags':Tag.objects.all()
        }
    )

@login_required
def postupdate(request,post_id):
    """创建更新帖子的视图"""

    try:
        post = Post._default_manager.get(id=post_id,author=request.user)
        post_media = post.postmedia_set.all()
    except:
        return Http404("帖子不存在！")   
    if request.method == "POST":
        form = UpdatePost(request.POST,instance=post)
        if form.is_valid():
            if post.title != form.cleaned_data['title'] :
                #创建唯一性slug
                base_slug = slugify(form.cleaned_data['title'])
                slug = base_slug
                for i in itertools.count(1):
                    if not Post._default_manager.filter(slug=slug).exclude(id=post_id).exists():
                        break
                    slug = f"{base_slug}-{i}"
                post.slug = slug
            #添加新标签
            post.tags.add(*form.cleaned_data['tags'])
            post.save()  
            messages.success(request,f"帖子<{post.title}>创建成功！")
            return redirect("blog:post_detail",
                            year=post.published.year,
                            month=post.published.month,
                            day = post.published.day,
                            post=post.slug
                            )
        else:
            messages.error(request,"表单验证错误！")
            print("表单错误！",form.errors)
    else:
        form = UpdatePost(instance=post)

    return render(
        request,
        "blog/post_update.html",
        {
            "form":form,
            "post":post,
            'post_media':post_media,
            'available_tags':Tag.objects.all()
        }
    )

@login_required
def post_delete(request,post_id):
    try:
        post = Post._default_manager.get(id=post_id)
    except Post.DoesNotExist:
        raise Http404("未查找此帖子！")
    if request.method == "POST":
        post.delete()
        messages.success(request,'帖子删除成功！')
        return redirect("blog:post_list")
    return render(
        request,
        'blog/post_confrim_delete.html',
        {
            'post':post
        }
    ) 

@login_required
def post_share(request,post_id):
    try:
        post = Post._default_manager.get(id=post_id)
    except Post.DoesNotExist:
        print('忒子未找到！')
        raise Http404("帖子未找到！")
    sent = False
    if request.method == 'POST':
        form = EmailPostForms(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            post_url = request.build_absolute_uri(
                post.get_absolute_url()
            )
            subject = (
                f"{cd['name']}({cd['email']})"
                f"推荐你读这篇{post.title}帖子！"
            )
            message = (
                f"阅读{post.title} at {post_url}\n\n"
                f"{cd['name']}的评论:{cd['comment']}"
            )
            send_mail (
                subject=subject,
                message=message,
                from_email=None,
                recipient_list=[cd['to']]
            )
            sent = True

        else:
            messages.error(request,form.errors)
    
    else:
        form = EmailPostForms()
    
    return render(
        request,
        "blog/post_share.html",
        {
            'post':post,
            'form':form,
            'sent':sent
        }
    )

@require_POST 
@login_required
def post_comment(request,post_id):
    try:
        post = Post._default_manager.get(id=post_id)
    except Post.DoesNotExist:
        raise Http404("帖子未找到！404！")
    #验证请求类型
    comment = None
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
    else:
        messages.error(request,"表单验证失败！")
        print('表单未通过验证！',form.errors)
    return render(
        request,
        "blog/comment.html",
        {
            'post':post,
            'form':form,
            'comment':comment
        }
    )






