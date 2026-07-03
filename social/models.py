from django.db import models
from django.contrib.auth.models import AbstractUser
from django.template.defaultfilters import slugify
from taggit.managers import TaggableManager
from django.urls import reverse
from taggit.models import Tag
# Create your models here.
from django_resized import ResizedImageField


class User(AbstractUser):
    birth_date = models.DateTimeField(null=True, blank=True, verbose_name='Birth Date')
    bio = models.TextField(null=True, blank=True, verbose_name='Biography')
    job = models.CharField(max_length=250, null=True, blank=True, )
    photo = models.ImageField(null=True, blank=True, upload_to='profile_images')
    phone = models.CharField(max_length=250)
    following = models.ManyToManyField('self', related_name='followers', through='Contact', symmetrical=False)

    def delete(self, *args, **kwargs):
        if self.photo:
            photo_storage, photo_path = self.photo.storage, self.photo.path
            photo_storage.delete(photo_path)
        super().delete(*args, **kwargs)

    # def get_absolute_url(self):
    #     return reverse('social:user-detail', kwargs={'username': self.username})

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    description = models.TextField(max_length=1000)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)
    tags = TaggableManager()
    likes = models.ManyToManyField(User, related_name='post_liked', blank=True)
    total_likes = models.PositiveIntegerField(default=0)
    saved_by = models.ManyToManyField(User, related_name='saved_posts', blank=True)

    class Meta:
        ordering = ['-created', '-total_likes']
        indexes = [models.Index(fields=['-created', '-total_likes'])]
    def get_absolute_url(self):
        return reverse('social:post-detail', kwargs={'post_id': self.id}) # type: ignore

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        current_tags = list(self.tags.all())
        self.tags.clear()
        for tag in current_tags:
            slugified_name = slugify(tag.name)
            self.tags.add(slugified_name)

    def __str__(self):  # override
        return self.author.username

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=250)
    message = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

class Image(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='images')
    title = models.CharField(max_length=1000, null=True, blank=True)
    description = models.TextField(max_length=1000, null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    image_file = ResizedImageField(size=[500, 500], quality=100,
                                   crop=['middle', 'center'], scale=0.5, upload_to='post_images')

    def __str__(self):
        return self.title if self.title else 'None'

    class Meta:
        ordering = ['-created']
        indexes = [models.Index(fields=['-created'])]

class Contact(models.Model):
    user_from = models.ForeignKey(User, related_name='user_from_set', on_delete=models.CASCADE)
    user_to = models.ForeignKey(User, related_name='user_to_set', on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=['-created'])]
        ordering = ('-created',)
    def __str__(self):
        return f'{self.user_from} follows {self.user_to}'

class Ticket(models.Model):
    user = models.ForeignKey(User, related_name='tickets', on_delete=models.CASCADE)
    message = models.TextField()
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    subject = models.CharField(max_length=200)
    admin_message = models.TextField(blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created']
        indexes = [models.Index(fields=['-created'])]

    def __str__(self):  # override
        return self.subject

