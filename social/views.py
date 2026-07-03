import os.path

import django.db.models
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.contrib.postgres.search import TrigramSimilarity
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from social.forms import *
from django.core.mail import send_mail
from .models import *
from django.db.models import Q
from .forms import *
from taggit.models import Tag
from django.shortcuts import get_object_or_404
from django.db.models import Count
from taggit.models import Tag
from django.db.models.functions import Cast
from django.db.models import TextField
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage


def post_paginator(request, posts):
    paginator = Paginator(posts, 2)
    current_page = request.GET.get('page', 1)

    try:
        posts = paginator.page(current_page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = []
    return posts, paginator
@login_required
def profile(request):
    posts = Post.objects.filter(author=request.user)
    saved_posts = request.user.saved_posts.all()
    context = {
        'posts':posts,
        'saved_posts': saved_posts
    }
    return render(request, 'social/profile.html', context)

class UserLogin(LoginView):

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return render(request, 'registration/login.html')
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        if 'action_button' in request.POST:
            if request.POST.get('action_button') == 'Yes':
                logout(request)
                return redirect('social:login')
            else:
                return redirect('social:profile')
        return super().post(request, *args, **kwargs)
@login_required
def user_logout(request):
    if request.method == 'POST':
        print('POST: ',  request.POST.get('action_button'))
        if request.POST.get('action_button') == 'Yes':
            messages.success(request, 'You\'re logged out')
            logout(request)
            return redirect('social:login')
        else:
            return redirect('social:profile')
    return render(request, 'registration/logout.html')

def user_register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            cd = form.cleaned_data
            user = form.save(commit=False)
            user.set_password(cd['password'])
            user.save()
            return render(request, 'registration/user_register-done.html', {'form': form})
    else:
        form = UserRegisterForm()
    return render(request, 'registration/user_register.html', {'form': form})


@login_required
def user_edit(request):
    if request.method == 'POST':
        form = UserEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return render(request, 'registration/user_edit-done.html', {'form': form})
    else:
        form = UserEditForm(instance=request.user)
    return render(request, 'registration/user_register.html', {'form': form})


# @login_required
# def ticket(request):
#     if request.method == "POST":
#         form = TicketForm(request.POST)
#         if form.is_valid():
#             cd = form.cleaned_data
#             message = f"{cd['name']}\n{cd['email']}\n{cd['phone']}\n{cd['message']}"
#             sender_mail = 'erfanfekry@gmail.com'
#             receiver_mail = 'erfan_fekri@email.kntu.ac.ir'
#             send_mail(cd['subject'], message, sender_mail, [receiver_mail], fail_silently=False)
#             sent = True
#     else:
#         form = TicketForm()
#     return render(request, 'forms/ticket.html', {'form': form, 'sent': sent})

@login_required
def ticket(request):
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            Ticket.objects.create(user=request.user, message=cd['message'], name=cd['name'],
                                  email=cd['email'], phone=cd['phone'],
                                  subject=cd['subject']
                                  )
            # message = f"{cd['name']}\n{cd['email']}\n{cd['phone']}\n{cd['message']}"
            # sender_mail = 'erfanfekry@gmail.com'
            # receiver_mail = cd['email']
            # send_mail(cd['subject'], message, sender_mail, [receiver_mail], fail_silently=False)
            # sent = True
            return redirect( 'social:post_list')
    else:
        form = TicketForm()
    return render(request, 'forms/ticket.html', {'form': form})


@login_required
def post_list(request, tag_slug=None, pagination=True):
    tags = None
    paginator = None
    if tag_slug:
        tags = Tag.objects.filter(name__in=[tag_slug])
        posts = Post.objects.select_related('author').filter(tags__in=tags)
    else:
        posts = Post.objects.select_related('author').all()

    if pagination:
        posts, paginator = post_paginator(request, posts)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/post_list_ajax.html', {'posts':posts})
    context = {
        'posts': posts,
        'tag_slug' : tag_slug,
    }
    return render(request, 'social/post_list.html', context)

@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    main_tags = list(post.tags.all())
    similar_posts = Post.objects.filter(tags__in=main_tags).annotate(tag_num =Count('tags'))\
    .order_by('-tag_num', '-created').exclude(id=post_id)[:3]
    comments = post.comments.all()

    context = {
        'post': post,
        'similar_posts': similar_posts,
        'comments': comments,
        'comment_form' : CommentForm()
    }
    return render(request,'social/post_detail.html', context)
@login_required
def create_post(request):
    if request.method == 'POST':
        form = CreatePostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            for img in request.FILES.getlist('img'):
                title = os.path.basename(img.name)
                Image.objects.create(post= post, title=title, image_file=img)
            form.save_m2m()

            raw_tags = post.tags.all()
            for tag in raw_tags:
                post.tags.remove(tag)
                post.tags.add(slugify(tag.name))
            return redirect('social:profile')
    else:
        form = CreatePostForm()
    return render(request, 'forms/create_post.html', {'form': form})
@login_required
def search_view(request, pagination=True):
            tags = None
            paginator = None
            query = request.GET.get('query', '')
            if query != '':
            # form = SearchForm(data=request.GET)
            # if form.is_valid():
            #     query = form.cleaned_data['query']
                results1 = Post.objects.annotate(similarity=TrigramSimilarity('tags__name', query)).filter(similarity__gt=0.3)
                results2 = (Post.objects. annotate(similarity=TrigramSimilarity('description', query)).
                            filter(similarity__gt=0.1))
                posts = (results1 | results2).select_related('author').distinct()

                if pagination:
                    posts, paginator = post_paginator(request, posts)
                context = {
                    'query':query,
                    'posts': posts,
                    'paginator':paginator
                }
                return render(request, 'social/post_list.html', context)
            else:
                return redirect(request.META.get('HTTP_REFERER'))
# @login_required
# def comment_view(request, post_id):
#     print(post_id)
#     if request.method == 'POST':
#         print(request.POST)
#         form = CommentForm(request.POST)
#         if form.is_valid():
#             comment = form.save(commit=False)
#             comment.post = get_object_or_404(Post, id=post_id)
#             comment.save()
#             return redirect(request.META.get('HTTP_REFERER'))
#     else:
#         form = CommentForm()
#     return render (request, 'forms/comment_form.html', {'form': form})

@login_required
def comment_view(request, post_id):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if 'post_id' in request.GET:
            print('im in')
            post_id = request.GET.get('post_id')
            post = get_object_or_404(Post, id=post_id)
            name = request.GET.get('name')
            message = request.GET.get('message')
            comment = Comment.objects.create(post=post, name=name, message=message)
            rendered_html = render(request, "social/comment_ajax.html", {"comment": comment}).content.decode('utf-8')
            response_data = {'html_snippet': rendered_html,
                             'comment_count': post.comments.count()
            }
            return JsonResponse(response_data)
    else:
        form = CommentForm()
        return render (request, 'forms/comment_form.html', {'form': form})

    #     print(request.POST)
    #     form = CommentForm(request.POST)
    #     if form.is_valid():
    #         comment = form.save(commit=False)
    #         comment.post = get_object_or_404(Post, id=post_id)
    #         comment.save()
    #         return redirect(request.META.get('HTTP_REFERER'))
    # else:
    #     form = CommentForm()
    # return render (request, 'forms/comment_form.html', {'form': form})



@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        form = CreatePostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            for img in request.FILES.getlist('img'):
                title = os.path.basename(img.name)
                Image.objects.create(post=post, title=title,  image_file=img)
            form.save_m2m()

            raw_tags = post.tags.all()
            for tag in raw_tags:
                post.tags.remove(tag)
                post.tags.add(slugify(tag.name))
            return redirect('social:profile')
    else:
        form = CreatePostForm(instance=post)
    return render(request, 'forms/create_post.html', {'form': form, 'post':post})
@login_required

def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    for img in post.images.all():
        im_storage, im_path = img.image_file.storage, img.image_file.path
        im_storage.delete(im_path)
    post.delete()
    return redirect(request.META.get('HTTP_REFERER'))
@login_required

def delete_image(request, image_id):
    img = get_object_or_404(Image, id=image_id)
    im_storage, im_path = img.image_file.storage, img.image_file.path
    im_storage.delete(im_path)
    img.delete()
    return redirect(request.META.get('HTTP_REFERER'))
@login_required
@require_POST
def like_post(request):
    post_id = request.POST.get('post_id')
    if post_id:
        post = get_object_or_404(Post, id=post_id)
        user = request.user
        if user in post.likes.all():
            post.likes.remove(user)
            liked = False
        else:
            post.likes.add(user)
            liked = True
        post_likes_count = post.likes.count()
        user_liked = ''
        for user in post.likes.all():
            user_liked += f'{user.username}, '
        response_data = {
            'liked': liked,
            'likes_count': post_likes_count,
            'user_liked': user_liked[:-2]
        }
    else:
        response_data = {'error': 'invalid post id'}

    return JsonResponse(response_data)

@login_required
@require_POST
def save_post(request):
    post_id = request.POST.get('post_id')
    if post_id:
        post = get_object_or_404(Post, id=post_id)
        user = request.user
        if user in post.saved_by.all():
            post.saved_by.remove(user)
            saved = False
        else:
            post.saved_by.add(user)
            saved = True

        response_data = {'saved': saved}
    else:
        response_data = {'error': 'invalid post id'}

    return JsonResponse(response_data)
@login_required
def user_list(request, username=None):
    if username:
        users = []
        user = get_object_or_404(User, username=username, is_active=True)
        redirect_to = request.GET.get('redirect_to')
        if redirect_to == 'following':
            users = user.following.filter(is_active=True).all()
        elif redirect_to == 'followers':
            users = user.followers.filter(is_active=True).all()
        return render(request, 'users/user_list.html', {'users': users, 'redirect_to': redirect_to })

    else:
        users = User.objects.filter(is_active=True)
        return render(request, 'users/user_list.html', {'users': users})


def user_detail(request, username):
    user = get_object_or_404(User, username=username, is_active=True)
    return render(request, 'users/user_detail.html', {'user': user})

@login_required
@require_POST
def user_follow(request):
    print('user id found')
    user_id = request.POST.get('user_id')
    if user_id:
        try:
            user = get_object_or_404(User, id=user_id)
            if user in request.user.following.all():
                Contact.objects.get(user_from=request.user, user_to=user).delete()
                follow = False
            else:
                Contact.objects.get_or_create(user_from=request.user, user_to=user)
                follow = True
            posts_count = user.posts.count()
            following_count =  user.following.count()
            followers_count = user.followers.count()
            response_data = {
                'follow': follow,
                'posts_count': posts_count,
                'following_count': following_count,
                'followers_count': followers_count
            }
        except User.DoesNotExist:
            response_data = {'error': 'User does not exist'}
    else:
        response_data = {'error': 'request is invalid'}
    return JsonResponse(response_data)

def ticket_message_view(request):
    tickets = Ticket.objects.filter(user=request.user).exclude(admin_message=None)

    print(tickets)
    return render(request, 'messages/ticket_messages.html', {'tickets': tickets})


