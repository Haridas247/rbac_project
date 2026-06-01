from django.contrib import admin
from django.utils.html import format_html
from .models import Permission, Role, UserRole, AuditLog


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display  = ('name', 'codename', 'category', 'created_at')
    list_filter   = ('category',)
    search_fields = ('name', 'codename')


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display      = ('name', 'description', 'permission_count', 'created_at')
    search_fields     = ('name',)
    filter_horizontal = ('permissions',)

    def permission_count(self, obj):
        count = obj.permissions.count()
        return format_html(
            '<span style="background:#417690;color:white;padding:2px 8px;border-radius:4px;">{} permissions</span>',
            count
        )
    permission_count.short_description = 'Permissions'


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display  = ('user', 'role', 'assigned_by', 'assigned_at')
    list_filter   = ('role',)
    search_fields = ('user__username', 'role__name')

    def save_model(self, request, obj, form, change):
        if not change:
            obj.assigned_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display    = ('user', 'permission_code', 'status_badge', 'resource', 'ip_address', 'timestamp')
    list_filter     = ('allowed', 'action', 'timestamp')
    search_fields   = ('user__username', 'permission_code', 'resource')
    readonly_fields = ('user', 'action', 'permission_code', 'resource', 'allowed', 'ip_address', 'timestamp', 'details')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def status_badge(self, obj):
        if obj.allowed:
            return format_html('<span style="background:#28a745;color:white;padding:2px 10px;border-radius:4px;">✓ Allowed</span>')
        return format_html('<span style="background:#dc3545;color:white;padding:2px 10px;border-radius:4px;">✗ Denied</span>')
    status_badge.short_description = 'Status'