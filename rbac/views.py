from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .utils import (
    permission_required,
    role_required,
    any_permission_required,
    has_permission,
    get_user_role,
    get_user_permissions,
)

def front_page(request):
    user_perms = get_user_permissions(request.user) if request.user.is_authenticated else []
    
    context = {
        'user': request.user,
        'custom_permissions': user_perms, # Send the list to HTML
    }
    return render(request, "rbac/index.html")  

@login_required
def my_profile(request):
    role        = get_user_role(request.user)
    permissions = get_user_permissions(request.user)
    return JsonResponse({
        'user'        : request.user.username,
        'role'        : role.name if role else None,
        'permissions' : permissions,
    })


@permission_required('post.create')
def create_post(request):
    return JsonResponse({'message': 'Post created.', 'user': request.user.username})


@permission_required('post.delete')
def delete_post(request):
    return JsonResponse({'message': 'Post deleted.', 'user': request.user.username})


@role_required('Admin')
def admin_panel(request):
    return JsonResponse({'message': 'Welcome Admin.', 'user': request.user.username})


@any_permission_required('post.edit', 'post.publish')
def manage_post(request):
    return JsonResponse({'message': 'You can manage this post.', 'user': request.user.username})


@login_required
def post_detail(request):
    return JsonResponse({
        'user'        : request.user.username,
        'can_edit'    : has_permission(request.user, 'post.edit'),
        'can_delete'  : has_permission(request.user, 'post.delete'),
        'can_publish' : has_permission(request.user, 'post.publish'),
    })
