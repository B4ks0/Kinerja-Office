from django.contrib import admin
from .models import Department, Employee, Performance


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'created_at')
	search_fields = ('name',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
	list_display = ('id', 'nip', 'name', 'department', 'position', 'status', 'join_date')
	list_filter = ('status', 'department')
	search_fields = ('nip', 'name', 'email')
	raw_id_fields = ('department',)


@admin.register(Performance)
class PerformanceAdmin(admin.ModelAdmin):
	list_display = ('id', 'employee', 'evaluation_date', 'attendance', 'task_completion', 'quality_of_work')
	list_filter = ('evaluation_date',)
	search_fields = ('employee__name', 'notes')
	raw_id_fields = ('employee', 'evaluator')
