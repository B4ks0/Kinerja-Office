from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Employee, Department, Goal

class PermissionTestCase(TestCase):
    def setUp(self):
        # Create departments
        self.dept1 = Department.objects.create(name="IT Dept", description="IT Department")
        self.dept2 = Department.objects.create(name="HR Dept", description="HR Department")

        # Create employees
        from datetime import date
        self.employee1 = Employee.objects.create(
            nip="12345678",
            name="John Doe",
            department=self.dept1,
            position="Staff",
            email="john@example.com",
            phone="123456789",
            status="ACTIVE",
            join_date=date.today(),
        )
        self.employee2 = Employee.objects.create(
            nip="87654321",
            name="Jane Smith",
            department=self.dept2,
            position="Manager",
            email="jane@example.com",
            phone="987654321",
            status="ACTIVE",
            join_date=date.today(),
        )

        # Create users
        self.user1 = User.objects.create_user(username="12345678", password="12345678", is_staff=False, is_superuser=False)
        self.user2 = User.objects.create_user(username="87654321", password="87654321", is_staff=True, is_superuser=False)
        self.admin = User.objects.create_user(username="admin", password="admin", is_staff=True, is_superuser=True)

        # Create goals
        self.goal1 = Goal.objects.create(
            employee=self.employee1,
            title="Test Goal 1",
            description="Test description",
            created_by=self.employee2
        )
        self.goal2 = Goal.objects.create(
            employee=self.employee2,
            title="Test Goal 2",
            description="Test description",
            created_by=self.employee2
        )

        self.client = Client()

    def test_employee_list_regular_user_denied(self):
        """Regular employees should be denied access to employee list"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:employee_list'))
        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

    def test_employee_list_staff_allowed(self):
        """Staff users should be allowed access to employee list"""
        self.client.login(username="87654321", password="87654321")
        response = self.client.get(reverse('employees:employee_list'))
        self.assertEqual(response.status_code, 200)

    def test_employee_detail_regular_user_own_profile(self):
        """Regular employees can view their own profile"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:employee_detail', kwargs={'nip': '12345678'}))
        self.assertEqual(response.status_code, 200)

    def test_employee_detail_regular_user_other_profile_denied(self):
        """Regular employees cannot view other profiles"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:employee_detail', kwargs={'nip': '87654321'}))
        self.assertEqual(response.status_code, 302)  # Redirect to own profile

    def test_employee_update_regular_user_own_profile(self):
        """Regular employees can update their own profile"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:employee_update', kwargs={'nip': '12345678'}))
        self.assertEqual(response.status_code, 200)

    def test_employee_update_regular_user_other_profile_denied(self):
        """Regular employees cannot update other profiles"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:employee_update', kwargs={'nip': '87654321'}))
        self.assertEqual(response.status_code, 302)  # Redirect to own profile

    def test_goal_list_regular_user_own_goals(self):
        """Regular employees can only see their own goals"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:goal_list'))
        self.assertEqual(response.status_code, 200)
        # Check that only employee's goals are shown
        self.assertContains(response, "Test Goal 1")
        self.assertNotContains(response, "Test Goal 2")

    def test_goal_list_staff_all_goals(self):
        """Staff can see all goals"""
        self.client.login(username="87654321", password="87654321")
        response = self.client.get(reverse('employees:goal_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Goal 1")
        self.assertContains(response, "Test Goal 2")

    def test_goal_create_regular_user_own_goal(self):
        """Regular employees can create goals for themselves"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:goal_create'))
        self.assertEqual(response.status_code, 200)

    def test_goal_create_regular_user_other_goal_denied(self):
        """Regular employees cannot create goals for others"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:goal_create', kwargs={'nip': '87654321'}))
        self.assertEqual(response.status_code, 302)  # Redirect to own goal creation

    def test_goal_update_regular_user_own_goal(self):
        """Regular employees can update their own goals"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:goal_update', kwargs={'goal_id': self.goal1.id}))
        self.assertEqual(response.status_code, 200)

    def test_goal_update_regular_user_other_goal_denied(self):
        """Regular employees cannot update other goals"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:goal_update', kwargs={'goal_id': self.goal2.id}))
        self.assertEqual(response.status_code, 302)  # Redirect to goal list

    def test_goal_delete_regular_user_own_goal(self):
        """Regular employees can delete their own goals"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:goal_delete', kwargs={'goal_id': self.goal1.id}))
        self.assertEqual(response.status_code, 200)

    def test_goal_delete_regular_user_other_goal_denied(self):
        """Regular employees cannot delete other goals"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:goal_delete', kwargs={'goal_id': self.goal2.id}))
        self.assertEqual(response.status_code, 302)  # Redirect to goal list

    def test_analytics_regular_user_denied(self):
        """Regular employees should be denied access to analytics"""
        self.client.login(username="12345678", password="12345678")
        response = self.client.get(reverse('employees:analytics'))
        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

    def test_analytics_staff_allowed(self):
        """Staff users should be allowed access to analytics"""
        self.client.login(username="87654321", password="87654321")
        response = self.client.get(reverse('employees:analytics'))
        self.assertEqual(response.status_code, 200)
