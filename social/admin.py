from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.core.mail import send_mail

from .models import *
# Register your models here
# @admin.register(Image)
# class ImageAdmin2(admin.ModelAdmin):
#     list_display = ['title', 'description']
#     ordering = ['title']

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0

class ImageInline(admin.TabularInline):
    model = Image
    extra = 0

# class CommentInlines(admin.StackedInline):
#     model = Comment

@admin.register(User)
class UserAdmin(UserAdmin):
    list_display = ['username', 'phone', 'first_name', 'last_name']
    fieldsets = UserAdmin.fieldsets + (('Additional Information', {'fields':('birth_date', 'bio', 'job', 'phone', 'photo')}),)


def deactivate_selected(modeladmin, request, queryset):
    item_count = queryset.update(active=False)
    modeladmin.message_user(request, f'{item_count} Posts were rejected')
deactivate_selected.short_description = 'deactivate'


def activate_selected(modeladmin, request, queryset):
    item_count = queryset.update(active=True)

    for post in queryset:
        user_email = post.author.email
        subject = 'Your post was published'
        message = f'Your post with description "{post.description[:20] + " ..."}" was accepted by admin'
        send_mail(subject, message, 'erfanfekry@gmail.com', [user_email], fail_silently=False)

    modeladmin.message_user(request, f'{item_count} Posts were accepted')
    modeladmin.message_user(request, f'{item_count} acceptance emails were sent to users.')
activate_selected.short_description = 'activate'

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['author',  'created']
    ordering = ['-created']
    search_fields = ['description']
    inlines = [CommentInline, ImageInline]
    actions = [deactivate_selected, activate_selected]

admin.site.register(Contact)

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['user', 'subject', 'created']
