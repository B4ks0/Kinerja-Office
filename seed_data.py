import os
import django
import random
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinerja_office.settings')
django.setup()

from faker import Faker
from employees.models import Department, Employee, Performance, Goal
from django.contrib.auth.models import User
from django.db import transaction

fake = Faker('id_ID')

NUM_DEPARTMENTS = 8
NUM_EMPLOYEES = 200
MONTHS_OF_HISTORY = 12

POSITIONS = [
    'Staff', 'Senior Staff', 'Assistant Manager', 'Supervisor', 'Manager',
    'Administrator', 'Analyst', 'Engineer', 'Coordinator'
]

def create_departments():
    departments = []
    for i in range(NUM_DEPARTMENTS):
        name = f"{fake.job().split(' ')[0]} Dept {i+1}"
        departments.append(Department(name=name, description=fake.sentence()))
    Department.objects.all().delete()
    Department.objects.bulk_create(departments)
    print(f"Created {Department.objects.count()} departments")
    return list(Department.objects.all())

def create_employees(departments):
    Employee.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()  # Keep superusers, delete others
    employees = []
    used_nips = set()
    used_emails = set()

    for i in range(NUM_EMPLOYEES):
        # generate a unique numeric NIP
        while True:
            nip = str(random.randint(10000000, 99999999))
            if nip not in used_nips:
                used_nips.add(nip)
                break

        name = fake.name()
        email = name.lower().replace(' ', '.') + f"{random.randint(1,999)}@example.com"
        # ensure unique email
        while email in used_emails:
            email = name.lower().replace(' ', '.') + f"{random.randint(1,9999)}@example.com"
        used_emails.add(email)

        dept = random.choice(departments)
        position = random.choice(POSITIONS)
        phone = fake.phone_number()[:15]
        status = random.choice(['ACTIVE', 'INACTIVE', 'ON_LEAVE'])
        join_date = fake.date_between(start_date='-5y', end_date='today')

        employees.append(Employee(
            nip=nip,
            name=name,
            department=dept,
            position=position,
            email=email,
            phone=phone,
            status=status,
            join_date=join_date
        ))

    Employee.objects.bulk_create(employees)
    print(f"Created {Employee.objects.count()} employees")

    # Create user accounts for employees
    for employee in Employee.objects.all():
        # Create user with NIP as username and password
        user, created = User.objects.get_or_create(
            username=employee.nip,
            defaults={
                'email': employee.email,
                'first_name': employee.name.split()[0] if employee.name.split() else '',
                'last_name': ' '.join(employee.name.split()[1:]) if len(employee.name.split()) > 1 else '',
                'is_staff': False,  # Regular staff, not admin
                'is_superuser': False,
            }
        )
        if created:
            user.set_password(employee.nip)  # Set password to NIP
            user.save()

    print(f"Created {User.objects.filter(is_superuser=False).count()} user accounts")
    return list(Employee.objects.all())

def create_goals(employees):
    Goal.objects.all().delete()
    goal_objs = []

    # Goal templates based on department and position
    goal_templates = {
        'technical': [
            'Complete {skill} certification within {months} months',
            'Implement {project_type} system for department',
            'Improve code quality by {percentage}% through code reviews',
            'Lead {team_size} person development team on {project}',
            'Optimize {system} performance by {percentage}%',
            'Develop {feature} feature for {application}',
            'Mentor {number} junior developers',
            'Reduce bug rate by {percentage}% in {quarter}',
        ],
        'management': [
            'Increase team productivity by {percentage}%',
            'Implement new {process} process across department',
            'Reduce project delivery time by {percentage}%',
            'Train {number} employees on {skill}',
            'Improve department satisfaction score by {percentage}%',
            'Complete {certification} management certification',
            'Lead {initiative} initiative across organization',
            'Develop succession plan for {number} key positions',
        ],
        'administrative': [
            'Streamline {process} process saving {hours} hours monthly',
            'Implement new {system} system for office',
            'Reduce administrative errors by {percentage}%',
            'Complete {training} training program',
            'Organize {event} for {number} participants',
            'Improve document processing time by {percentage}%',
            'Develop {policy} policy for department',
            'Coordinate {project} project across teams',
        ],
        'general': [
            'Improve customer satisfaction by {percentage}%',
            'Complete {course} professional development course',
            'Increase sales/revenue by {percentage}%',
            'Develop {skill} skills through training',
            'Contribute to {initiative} company initiative',
            'Achieve {certification} certification',
            'Mentor {number} colleagues',
            'Lead {project} cross-functional project',
        ]
    }

    # Map positions to goal categories
    position_categories = {
        'Manager': 'management',
        'Supervisor': 'management',
        'Assistant Manager': 'management',
        'Administrator': 'administrative',
        'Coordinator': 'administrative',
        'Analyst': 'technical',
        'Engineer': 'technical',
        'Staff': 'general',
        'Senior Staff': 'general',
    }

    today = date.today()

    for emp in employees:
        # Determine goal category based on position
        category = position_categories.get(emp.position, 'general')

        # Number of goals per employee (1-4)
        num_goals = random.randint(1, 4)

        for _ in range(num_goals):
            # Select random template
            template = random.choice(goal_templates[category])

            # Generate goal data based on template
            goal_data = {
                'skill': random.choice(['Python', 'JavaScript', 'Project Management', 'Leadership', 'Data Analysis', 'Communication', 'Agile', 'Scrum']),
                'months': random.randint(3, 12),
                'percentage': random.randint(10, 50),
                'project_type': random.choice(['inventory', 'HR', 'financial', 'reporting', 'automation']),
                'team_size': random.randint(2, 8),
                'project': random.choice(['website redesign', 'mobile app', 'database migration', 'API development']),
                'system': random.choice(['database', 'server', 'network', 'application']),
                'feature': random.choice(['user authentication', 'reporting dashboard', 'notification system', 'search functionality']),
                'application': random.choice(['CRM', 'ERP', 'HRMS', 'inventory system']),
                'number': random.randint(2, 10),
                'quarter': random.choice(['Q1', 'Q2', 'Q3', 'Q4']),
                'process': random.choice(['approval', 'onboarding', 'procurement', 'reporting']),
                'hours': random.randint(5, 20),
                'certification': random.choice(['PMP', 'Six Sigma', 'ITIL', 'AWS', 'Google Cloud']),
                'initiative': random.choice(['diversity', 'sustainability', 'digital transformation', 'employee engagement']),
                'training': random.choice(['compliance', 'safety', 'software', 'leadership']),
                'event': random.choice(['training workshop', 'team building', 'conference', 'seminar']),
                'policy': random.choice(['remote work', 'data security', 'performance review', 'attendance']),
                'course': random.choice(['leadership', 'communication', 'technical', 'business analysis']),
                'initiative': random.choice(['quality improvement', 'cost reduction', 'customer service', 'innovation']),
            }

            # Format the title using template
            title = template.format(**{k: v for k, v in goal_data.items() if '{' + k + '}' in template})

            # Generate description
            description = fake.paragraph(nb_sentences=2)

            # Target date (1-12 months from now)
            target_date = today + timedelta(days=random.randint(30, 365))

            # Status based on target date
            if target_date < today:
                status = random.choice(['COMPLETED', 'CANCELLED'])
                progress = 100 if status == 'COMPLETED' else random.randint(0, 50)
            elif (target_date - today).days < 30:
                status = random.choice(['IN_PROGRESS', 'COMPLETED'])
                progress = random.randint(70, 100) if status == 'COMPLETED' else random.randint(50, 90)
            else:
                status = random.choice(['NOT_STARTED', 'IN_PROGRESS'])
                progress = 0 if status == 'NOT_STARTED' else random.randint(10, 60)

            # Created by (manager or supervisor from same department, or self)
            managers = [e for e in employees if e.department == emp.department and
                       e.position in ['Manager', 'Supervisor', 'Assistant Manager']]
            if managers:
                created_by = random.choice(managers)
            else:
                created_by = emp

            goal_objs.append(Goal(
                employee=emp,
                title=title,
                description=description,
                target_date=target_date,
                status=status,
                progress_percentage=progress,
                created_by=created_by
            ))

    # Bulk create goals
    Goal.objects.bulk_create(goal_objs)
    print(f"Created {Goal.objects.count()} goals")

def create_performances(employees):
    Performance.objects.all().delete()
    perf_objs = []

    today = date.today()
    # generate monthly evaluation dates for past MONTHS_OF_HISTORY months
    eval_dates = []
    for m in range(MONTHS_OF_HISTORY):
        # pick the first day of each month going back
        month_date = (today.replace(day=1) - timedelta(days=30*m)).replace(day=1)
        eval_dates.append(month_date)

    for emp in employees:
        # random number of reviews per employee (between 6 and MONTHS_OF_HISTORY)
        num_reviews = random.randint(max(6, MONTHS_OF_HISTORY//2), MONTHS_OF_HISTORY)
        chosen_dates = random.sample(eval_dates, num_reviews)
        for d in chosen_dates:
            attendance = random.randint(80, 100)  # percent-like
            task_completion = random.randint(60, 100)
            quality_of_work = random.randint(60, 100)
            notes = fake.sentence(nb_words=8)
            # simple evaluator chosen among employees (can be same)
            evaluator = random.choice(employees)
            perf_objs.append(Performance(
                employee=emp,
                evaluation_date=d,
                attendance=attendance,
                task_completion=task_completion,
                quality_of_work=quality_of_work,
                notes=notes,
                evaluator=evaluator
            ))

    # bulk create in chunks to avoid DB parameter limits
    CHUNK = 500
    created = 0
    with transaction.atomic():
        for i in range(0, len(perf_objs), CHUNK):
            Performance.objects.bulk_create(perf_objs[i:i+CHUNK])
            created += len(perf_objs[i:i+CHUNK])

    print(f"Created {Performance.objects.count()} performance records")

def main():
    print('Seeding database with fake data...')
    departments = create_departments()
    employees = create_employees(departments)
    create_performances(employees)
    create_goals(employees)
    print('Done.')

if __name__ == '__main__':
    main()
