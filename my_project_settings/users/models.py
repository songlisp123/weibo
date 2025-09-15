from django.db import models
from django.contrib.auth.models import User
from PIL import Image

# Create your models here.
class UserProfile(models.Model):
    """个人信息"""
    author = models.OneToOneField(User,on_delete=models.CASCADE,related_name="userprofile")
    image = models.ImageField(default='default.jpg',upload_to='profile_pics')

    def __str__(self):
        """返回实例的字符串值"""
        return f"{self.author.username}的个人信息"
    
    def get_image_url(self):
        if self.image:
            return self.image.url
        return '/media/default.jpg'
    
    def save(self,*args,**kwargs):
        super().save(*args,**kwargs)
        img = Image.open(self.image.path)

        if img.height > 300 or img.width > 300:
            output_size = (300,300)
            img.thumbnail(output_size)
            img.save(self.image.path)
    


    