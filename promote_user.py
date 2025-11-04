"""
Simple script to promote an existing user to staff+superuser.
Usage:
    python promote_user.py <username>

Run from project root (where manage.py lives). It sets DJANGO_SETTINGS_MODULE and calls Django setup.
"""
import os
import sys

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python promote_user.py <username>")
        sys.exit(1)

    username = sys.argv[1]

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinerja_office.settings')
    import django

    django.setup()

    from django.contrib.auth import get_user_model

    User = get_user_model()
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        print(f"User '{username}' does not exist.")
        sys.exit(2)

    user.is_staff = True
    user.is_superuser = True
    user.save()
    print(f"User '{username}' promoted to superuser.")
