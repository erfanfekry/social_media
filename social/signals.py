from django.core.mail import send_mail
from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver
from .models import *


@receiver(signal=m2m_changed, sender=Post.likes.through)
def total_likes_changed(sender, instance, **kwargs):
    instance.total_likes = instance.likes.count()
    instance.save()

@receiver(signal=post_delete, sender=Post)
def post_delete_changed(signal, instance, **kwargs):
    author = instance.author
    subject = 'Your post was deleted'
    message = f'Your post with title "{instance.description[:20] + "..."}" was deleted due the violation our policies.'
    send_mail(subject, message, 'erfanfekry@gmail.com', [author.email],
              fail_silently=False )
@receiver(signal=post_save, sender=User)
def profile_autofill(sender, instance, **kwargs):
    if not instance.photo:
        instance.photo = 'UI_images/avatar.jpg'
        instance.save()
    elif not instance.bio:
        instance.bio = 'Hey, I\'m new here.'
        instance.save()
    elif not instance.job:
        instance.job = 'Prostitute'
        instance.save()


