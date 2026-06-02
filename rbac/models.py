from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache

class Permission(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    codename    = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    category    = models.CharField(max_length=100, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.codename})"


class Role(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(Permission, blank=True, related_name='roles')
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def has_permission(self, codename):
        return self.permissions.filter(codename=codename).exists()


class UserRole(models.Model):
    user        = models.OneToOneField(User, on_delete=models.CASCADE, related_name='user_role')
    role        = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='users')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_roles')
    assigned_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.role.name}"


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('ACCESS_ALLOWED', 'Access Allowed'),
        ('ACCESS_DENIED',  'Access Denied'),
        ('ROLE_ASSIGNED',  'Role Assigned'),
        ('ROLE_REMOVED',   'Role Removed'),
    ]
    user            = models.ForeignKey(User, on_delete=models.CASCADE, related_name='audit_logs')
    action          = models.CharField(max_length=50, choices=ACTION_CHOICES)
    permission_code = models.CharField(max_length=100, blank=True)
    resource        = models.CharField(max_length=255, blank=True)
    allowed         = models.BooleanField(default=True)
    ip_address      = models.GenericIPAddressField(null=True, blank=True)
    timestamp       = models.DateTimeField(auto_now_add=True)
    details         = models.TextField(blank=True)

    def __str__(self):
        status = "✓" if self.allowed else "✗"
        return f"{status} {self.user.username} — {self.permission_code}"
   
    @receiver([post_save, post_delete], sender=UserRole)
    def clear_user_rbac_cache(sender, instance, **kwargs):
        cache.delete(f"user_role_{instance.user.id}")
        cache.delete(f"user_perms_{instance.user.id}")