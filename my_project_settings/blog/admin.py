from django.contrib import admin
from .models import Post , Comment ,PostMedia
# Register your models here.

class PostMediaInline(admin.TabularInline):
    model = PostMedia
    extra = 1

@admin.register(Post)
class AdminInterface(admin.ModelAdmin):
    inlines = [PostMediaInline]
    list_display = ["title" ,"author" ,"status","published"]
    list_per_page = 5
    list_filter = ["author","published","updated"]
    search_fields = ["author","title","body"]
    date_hierarchy = "published"
    raw_id_fields = ["author"]
    prepopulated_fields = {'slug':('title',)}
    show_facet = admin.ShowFacets.ALWAYS


@admin.register(Comment)
class CommentFace(admin.ModelAdmin):
    list_display = ["author" ,"email" ,"post","created",'active']
    list_filter = ["active","created","updated"]
    search_fields = ['author','email','body']
    show_facet = admin.ShowFacets.ALWAYS
