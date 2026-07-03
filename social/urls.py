from django.urls import path
from django.contrib.auth import views as auth_views
from social import views
app_name = 'social'
urlpatterns = [
    path('profile/', views.profile, name='profile'),
    # path('login/', auth_views.LoginView.as_view(), name='login'),
    path('login/', views.UserLogin.as_view(), name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('user-register/', views.user_register, name='user-register'),
    path('user-edit/', views.user_edit, name='user-edit'),
    path('ticket/', views.ticket, name='ticket'),
    path('change-password/', auth_views.PasswordChangeView.as_view(success_url='done'), name='password_change'),
    path('change-password/done/', auth_views.PasswordChangeDoneView.as_view(), name='password_change_done'),
    path('password-reset/', auth_views.PasswordResetView.as_view(success_url='done'), name='password-reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password-reset-done'),
    path('password-reset/<uidb64>/<token>', auth_views.PasswordResetConfirmView.as_view(success_url='/password-reset/complete'), name='password-reset-confirm'),
    path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(), name='password-reset-complete'),
    path('posts/', views.post_list, name='post_list'),
    path('posts/post/<slug:tag_slug>', views.post_list, name='post_list_by_tags'),
    path('create-post/', views.create_post, name='create_post'),
    path('posts/<int:post_id>/', views.post_detail, name='post-detail'),
    path('posts/search/', views.search_view, name='search'),
    path('posts/comment/<int:post_id>', views.comment_view, name='comment'),
    path('posts/edit/<int:post_id>', views.edit_post, name='edit-post'),
    path('post/delete-post/<int:post_id>', views.delete_post, name='delete-post'),
    path('post/delete-image/<int:image_id>', views.delete_image, name='delete-image'),
    path('like-post/', views.like_post, name='like-post'),
    path('save-post/', views.save_post, name='save-post'),
    path('users/', views.user_list, name='user-list'),
    path('users/<str:username>', views.user_detail, name='user-detail'),
    path('users/<str:username>/followers/', views.user_list, name='user-followers'),
    path('users/<str:username>/following/', views.user_list, name='user-following'),
    path('user-follow/', views.user_follow, name='user-follow'),
    path('messages/ticket-message', views.ticket_message_view, name='ticket-message'),









]