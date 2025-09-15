from . import views
from django.urls import path
from .feed import LatestPostsFeed
#设置命名空间
app_name = "blog"
#新的blog路由
urlpatterns = [
    path("",views.post_list,name="post_list"),
    path('post/<int:post_id>/share/',views.post_share,name='post_share'),
    path('tag/<slug:tag_slug>/taggit/',views.post_list,name='post_list_tag'),
    path('post/<int:post_id>/comment/',views.post_comment,name='post_comment'),
    path('post/<int:post_id>/delete/', views.post_delete, name='post_delete'),
    path("user_posts/<int:id>/posts/",views.user_posts,name="user_posts"),
    path("post/<int:year>/<int:month>/<int:day>/<slug:post>/detail/",
         views.post_detail,
         name="post_detail"),
    path("create_post/",views.newpost,name="create_post"),
    path("post/<int:post_id>/update/",views.postupdate,name="post_update"),
    path("feed/",LatestPostsFeed(),name='post_feed'),

]