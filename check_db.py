import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinerja_office.settings')
django.setup()

from django.conf import settings
from employees.models import Department, Employee, Performance

print('DATABASES setting:')
for k,v in settings.DATABASES.items():
    print(k, v)

print('\nCounts:')
print('Departments:', Department.objects.count())
print('Employees:', Employee.objects.count())
print('Performance records:', Performance.objects.count())

# print which DB engine is in use
engine = settings.DATABASES['default'].get('ENGINE')
print('\nActive DB engine:', engine)
