from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from rbac.models import Permission, Role, UserRole


class Command(BaseCommand):
    help = 'Seeds sample RBAC data'

    def handle(self, *args, **options):

        self.stdout.write('\nCreating permissions...')
        permissions = [
            ('post.view',    'View Post',    'Posts'),
            ('post.create',  'Create Post',  'Posts'),
            ('post.edit',    'Edit Post',    'Posts'),
            ('post.delete',  'Delete Post',  'Posts'),
            ('post.publish', 'Publish Post', 'Posts'),
            ('user.view',    'View User',    'Users'),
            ('user.ban',     'Ban User',     'Users'),
            ('user.delete',  'Delete User',  'Users'),
        ]
        perm_objects = {}
        for codename, name, category in permissions:
            p, _ = Permission.objects.get_or_create(
                codename=codename,
                defaults={'name': name, 'category': category}
            )
            perm_objects[codename] = p
            self.stdout.write(f'  ✓ {name}')

        self.stdout.write('\nCreating roles...')
        roles_data = {
            'Admin':  list(perm_objects.keys()),
            'Editor': ['post.view', 'post.create', 'post.edit', 'post.publish'],
            'Viewer': ['post.view'],
        }
        role_objects = {}
        for role_name, perms in roles_data.items():
            role, _ = Role.objects.get_or_create(name=role_name)
            role.permissions.set([perm_objects[p] for p in perms])
            role_objects[role_name] = role
            self.stdout.write(f'  ✓ {role_name}')

        self.stdout.write('\nCreating users...')
        users_data = [
            ('admin_user',  'Admin'),
            ('editor_user', 'Editor'),
            ('viewer_user', 'Viewer'),
        ]
        for username, role_name in users_data:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password('password123')
                user.save()
            UserRole.objects.get_or_create(user=user, defaults={'role': role_objects[role_name]})
            self.stdout.write(f'  ✓ {username} → {role_name} (password: password123)')

        self.stdout.write(self.style.SUCCESS('\nDone! RBAC is ready.\n'))