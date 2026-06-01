from django.urls import path
from . import views

urlpatterns = [
    path('me/',          views.my_profile,  name='my_profile'),
    path('post/create/', views.create_post, name='create_post'),
    path('post/delete/', views.delete_post, name='delete_post'),
    path('post/detail/', views.post_detail, name='post_detail'),
    path('post/manage/', views.manage_post, name='manage_post'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path("", views.front_page, name="front_page"),    
]