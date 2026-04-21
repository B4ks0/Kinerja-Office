from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/export/csv/', views.export_performance_csv, name='export_performance_csv'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/', views.employee_create, name='employee_create'),
    path('employees/<str:nip>/', views.employee_detail, name='employee_detail'),
    path('employees/<str:nip>/edit/', views.employee_update, name='employee_update'),
    path('goals/', views.goal_list, name='goal_list'),
    path('goals/create/', views.goal_create, name='goal_create'),
    path('goals/create/<str:nip>/', views.goal_create, name='goal_create_for_employee'),
    path('goals/<int:goal_id>/update/', views.goal_update, name='goal_update'),
    path('goals/<int:goal_id>/delete/', views.goal_delete, name='goal_delete'),
    path('departments/', views.department_list, name='department_list'),
    path('departments/create/', views.department_create, name='department_create'),
    path('departments/<int:dept_id>/', views.department_detail, name='department_detail'),
    path('departments/<int:dept_id>/edit/', views.department_update, name='department_update'),
    path('departments/<int:dept_id>/delete/', views.department_delete, name='department_delete'),
    path('analytics/', views.analytics, name='analytics'),
    path('spk/', views.spk_ranking, name='spk_ranking'),
    path('spk/kriteria/', views.spk_criteria, name='spk_criteria'),
    path('spk/kriteria/<int:criteria_id>/edit/', views.spk_criteria_edit, name='spk_criteria_edit'),
]
