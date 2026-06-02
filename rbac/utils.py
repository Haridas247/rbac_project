from functools import wraps
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from .models import UserRole, AuditLog

CACHE_TTL =300

def get_client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0]
    return request.META.get('REMOTE_ADDR')


def get_user_role(user):
  if not user.is_authenticated:
        return None
  cache_key = f"user_role_{user.id}"
  cached_role = cache.get(cache_key)
  if cached_role is not None:
      return cached_role  # Cache Hit!
  try:
        role = UserRole.objects.select_related('role').get(user=user).role
        cache.set(cache_key, role, CACHE_TTL)
        return role
  except UserRole.DoesNotExist:
        return None


def get_user_permissions(user):
    if not user.is_authenticated:
        return []
    cache_key = f"user_perms_{user.id}"
    cached_perms = cache.get(cache_key)
    
    if cached_perms is not None:
        return cached_perms 
        
    role = get_user_role(user)
    if role:
        perms = list(role.permissions.values_list('codename', flat=True))
        cache.set(cache_key, perms, CACHE_TTL)
        return perms
    return []


def has_permission(user, codename):
    if user.is_superuser:
        return True
    role = get_user_role(user)
    if not role:
        return False
    return role.has_permission(codename)


def has_role(user, role_name):
    if user.is_superuser:
        return True
    role = get_user_role(user)
    return role is not None and role.name == role_name


def log_access(user, permission_code, allowed, resource='', ip=None):
    action = 'ACCESS_ALLOWED' if allowed else 'ACCESS_DENIED'
    AuditLog.objects.create(
        user            = user,
        action          = action,
        permission_code = permission_code,
        resource        = resource,
        allowed         = allowed,
        ip_address      = ip,
    )


def permission_required(codename):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            allowed = has_permission(request.user, codename)
            log_access(request.user, codename, allowed, request.path, get_client_ip(request))
            if allowed:
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden(f"Access Denied. You need '{codename}' permission.")
        return wrapper
    return decorator


def role_required(role_name):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            allowed = has_role(request.user, role_name)
            log_access(request.user, f"role:{role_name}", allowed, request.path, get_client_ip(request))
            if allowed:
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden(f"Access Denied. You need '{role_name}' role.")
        return wrapper
    return decorator


def any_permission_required(*codenames):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            allowed = any(has_permission(request.user, c) for c in codenames)
            log_access(request.user, " OR ".join(codenames), allowed, request.path, get_client_ip(request))
            if allowed:
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden(f"Access Denied. You need one of: {', '.join(codenames)}")
        return wrapper
    return decorator