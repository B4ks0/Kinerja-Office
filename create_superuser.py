import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinerja_office.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

username = 'admin'
password = 'admin123'
email = 'admin@example.com'

if not User.objects.filter(username=username).exists():
    print('Creating superuser...')
    User.objects.create_superuser(username=username, email=email, password=password)
    print('Superuser created: username=admin password=admin123')
else:
    print('Superuser already exists')
