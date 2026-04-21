import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinerja_office.settings')
django.setup()

from employees.models import Department, Employee, Performance, Goal
from django.contrib.auth.models import User

def clear_dummy_data():
    print('Clearing all dummy data...')

    # Delete all goals
    Goal.objects.all().delete()
    print('✅ Goals cleared')

    # Delete all performance records
    Performance.objects.all().delete()
    print('✅ Performance records cleared')

    # Delete all employees (this will also delete associated user accounts via cascade)
    Employee.objects.all().delete()
    print('✅ Employees cleared')

    # Delete all departments
    Department.objects.all().delete()
    print('✅ Departments cleared')

    # Delete all non-superuser users (keep admin)
    User.objects.filter(is_superuser=False).delete()
    print('✅ Non-admin users cleared')

    print('All dummy data cleared. Admin account preserved.')

if __name__ == '__main__':
    clear_dummy_data()
