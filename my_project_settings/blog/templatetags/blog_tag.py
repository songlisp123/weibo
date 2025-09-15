import markdown
from django import template
from ..models import Post
from django.contrib.auth.models import User
from django.db.models import Count
from django.utils.safestring import mark_safe

register = template.Library()

@register.simple_tag
def total_post():
    return Post.objects.count()

@register.inclusion_tag('blog/lastest_posts.html')
def show_lastest_posts(count=5):
    lastest_posts = Post._default_manager.order_by('-published')[:count]
    return {
        'lastest_posts':lastest_posts
    }

@register.inclusion_tag("blog/get_most_commented_posts.html")
def get_most_commented_posts(count=5):
    posts = Post._default_manager.annotate(
        total_comments=Count('comments')
    ).order_by('-total_comments')[:count]
    return {
        'posts':posts
    }

@register.filter(name='markdown')
def markdown_format(text):
    return mark_safe(markdown.markdown(text))