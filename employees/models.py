from django.db import models
from django.contrib.auth.models import User

class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Employee(models.Model):
    EMPLOYMENT_STATUS = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('ON_LEAVE', 'On Leave'),
    ]

    nip = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    position = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True)
    status = models.CharField(max_length=20, choices=EMPLOYMENT_STATUS, default='ACTIVE')
    join_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.position}"

class Performance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    evaluation_date = models.DateField()
    attendance = models.IntegerField(default=0)
    task_completion = models.IntegerField(default=0)
    quality_of_work = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    strengths = models.TextField(blank=True, help_text="Key strengths demonstrated")
    improvements = models.TextField(blank=True, help_text="Areas for improvement")
    detailed_feedback = models.TextField(blank=True, help_text="Detailed performance feedback")
    evaluator = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, related_name='evaluations_given')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['employee', 'evaluation_date']

    def __str__(self):
        return f"Performance Review - {self.employee.name} - {self.evaluation_date}"

    @property
    def overall_score(self):
        """Calculate overall performance score out of 100"""
        return (self.attendance + self.task_completion + self.quality_of_work) / 3


class Goal(models.Model):
    STATUS_CHOICES = [
        ('NOT_STARTED', 'Not Started'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='goals')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NOT_STARTED')
    progress_percentage = models.IntegerField(default=0, help_text="Progress as percentage (0-100)")
    created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, related_name='goals_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.employee.name} - {self.title}"

    class Meta:
        ordering = ['-target_date']
