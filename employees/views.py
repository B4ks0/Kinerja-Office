from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg, Count, Q
from django.db.models.functions import TruncMonth
import json
import csv
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Employee, Department, Performance, Goal, SAWCriteria
from .forms import GoalForm, EmployeeForm, EmployeeSearchForm, DepartmentForm, SAWCriteriaForm, SAWFilterForm
from datetime import date


@login_required
def dashboard(request):
    # Add welcome message for first login
    if not request.session.get('welcome_shown', False):
        messages.success(request, 'Selamat datang di Kinerja Office! Sistem manajemen kinerja karyawan.')
        request.session['welcome_shown'] = True

    # Get search and filter parameters
    search_query = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')
    status_filter = request.GET.get('status', '')

    # Base querysets
    employees_qs = Employee.objects.select_related('department')
    performance_qs = Performance.objects.select_related('employee', 'employee__department')

    # Apply filters
    if search_query:
        employees_qs = employees_qs.filter(
            Q(name__icontains=search_query) |
            Q(nip__icontains=search_query) |
            Q(email__icontains=search_query)
        )
        performance_qs = performance_qs.filter(
            Q(employee__name__icontains=search_query) |
            Q(employee__nip__icontains=search_query)
        )

    if department_filter:
        employees_qs = employees_qs.filter(department_id=department_filter)
        performance_qs = performance_qs.filter(employee__department_id=department_filter)

    if status_filter:
        employees_qs = employees_qs.filter(status=status_filter)

    # Calculate totals (filtered if applicable)
    total_employees = employees_qs.count()
    total_departments = Department.objects.count()

    # Latest reviews (filtered)
    latest_reviews = performance_qs.order_by('-evaluation_date')[:5]

    # Averages (filtered)
    averages = performance_qs.aggregate(
        avg_attendance=Avg('attendance'),
        avg_task_completion=Avg('task_completion'),
        avg_quality=Avg('quality_of_work'),
    )

    # Prepare monthly averages for the chart (filtered)
    monthly_qs = (
        performance_qs
        .annotate(month=TruncMonth('evaluation_date'))
        .values('month')
        .annotate(
            avg_attendance=Avg('attendance'),
            avg_task=Avg('task_completion'),
            avg_quality=Avg('quality_of_work'),
        )
        .order_by('month')
    )

    labels = [item['month'].strftime('%Y-%m') for item in monthly_qs]
    attendance_series = [round(item['avg_attendance'] or 0, 2) for item in monthly_qs]
    task_series = [round(item['avg_task'] or 0, 2) for item in monthly_qs]
    quality_series = [round(item['avg_quality'] or 0, 2) for item in monthly_qs]

    chart_payload = {
        'labels': labels,
        'attendance': attendance_series,
        'task': task_series,
        'quality': quality_series,
    }

    # Department choices for filter
    departments = Department.objects.all()

    context = {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'latest_reviews': latest_reviews,
        'averages': averages,
        'chart_labels_json': json.dumps(chart_payload['labels']),
        'chart_data_json': json.dumps({
            'attendance': chart_payload['attendance'],
            'task': chart_payload['task'],
            'quality': chart_payload['quality'],
        }),
        'search_query': search_query,
        'department_filter': department_filter,
        'status_filter': status_filter,
        'departments': departments,
        'employee_status_choices': Employee.EMPLOYMENT_STATUS,
    }
    return render(request, 'employees/dashboard.html', context)


def export_performance_csv(request):
    """Export performance records as CSV. Restricted to authenticated staff users."""
    if not request.user.is_authenticated:
        return redirect('login')
    if not request.user.is_staff:
        return HttpResponseForbidden('You do not have permission to export data.')

    # Stream CSV
    qs = Performance.objects.select_related('employee').order_by('-evaluation_date')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="performance_export.csv"'

    writer = csv.writer(response)
    writer.writerow(['employee_nip', 'employee_name', 'department', 'evaluation_date', 'attendance', 'task_completion', 'quality_of_work', 'evaluator_nip'])
    for p in qs:
        writer.writerow([
            p.employee.nip if p.employee else '',
            p.employee.name if p.employee else '',
            p.employee.department.name if (p.employee and p.employee.department) else '',
            p.evaluation_date.isoformat(),
            p.attendance,
            p.task_completion,
            p.quality_of_work,
            p.evaluator.nip if p.evaluator else '',
        ])

    return response


@user_passes_test(lambda u: u.is_superuser)
def promote_user_view(request):
    """Simple web UI for superusers to promote other users to staff+superuser.

    Accessible only to existing superusers.
    """
    User = get_user_model()
    if request.method == 'POST':
        username = request.POST.get('username')
        try:
            user = User.objects.get(username=username)
            user.is_staff = True
            user.is_superuser = True
            user.save()
            from django.contrib import messages
            messages.success(request, f"User '{username}' promoted to superuser.")
            return redirect('employees:promote_user')
        except User.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'User not found.')

    users = User.objects.order_by('username')
    return render(request, 'employees/promote_user.html', {'users': users})


def register(request):
    """Simple user registration view using Django's built-in UserCreationForm.

    On success the user is redirected to the login page with a success message.
    """
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # If there are no superusers yet, make the first created user a master (superuser + staff).
            from django.contrib.auth import get_user_model
            User = get_user_model()
            if not User.objects.filter(is_superuser=True).exists():
                user.is_staff = True
                user.is_superuser = True
                user.save()
                messages.success(request, 'Master account created. You are now an administrator.')
            else:
                messages.success(request, 'Account created successfully. You may now log in.')
            return redirect('login')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def employee_detail(request, nip):
    """Display detailed employee profile with performance history and goals."""
    employee = get_object_or_404(Employee, nip=nip)

    # Check if user can access this employee's data
    if not request.user.is_superuser and not request.user.is_staff:
        # Regular employees can only view their own data
        try:
            user_employee = Employee.objects.get(nip=request.user.username)
            if user_employee.nip != nip:
                from django.contrib import messages
                messages.error(request, 'You can only view your own employee profile.')
                return redirect('employees:employee_detail', nip=user_employee.nip)
        except Employee.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'Employee profile not found.')
            return redirect('employees:dashboard')

    performances = Performance.objects.filter(employee=employee).order_by('-evaluation_date')
    goals = Goal.objects.filter(employee=employee).order_by('-target_date')

    # Calculate performance statistics
    perf_stats = performances.aggregate(
        avg_attendance=Avg('attendance'),
        avg_task=Avg('task_completion'),
        avg_quality=Avg('quality_of_work'),
        total_reviews=Count('id')
    )

    context = {
        'employee': employee,
        'performances': performances,
        'goals': goals,
        'perf_stats': perf_stats,
    }
    return render(request, 'employees/employee_detail.html', context)


@login_required
def employee_create(request):
    """Create a new employee."""
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f'Employee {employee.name} created successfully.')
            return redirect('employees:employee_detail', nip=employee.nip)
    else:
        form = EmployeeForm()
        # Set join_date to today by default
        from django.utils import timezone
        form.initial['join_date'] = timezone.now().date()

    context = {
        'form': form,
        'title': 'Tambah Karyawan Baru',
    }
    return render(request, 'employees/employee_form.html', context)


@login_required
def employee_update(request, nip):
    """Update an existing employee."""
    employee = get_object_or_404(Employee, nip=nip)

    # Check permissions
    if not request.user.is_superuser and not request.user.is_staff:
        # Regular employees can only update their own profile
        try:
            user_employee = Employee.objects.get(nip=request.user.username)
            if user_employee.nip != nip:
                from django.contrib import messages
                messages.error(request, 'You can only edit your own employee profile.')
                return redirect('employees:employee_detail', nip=user_employee.nip)
        except Employee.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'Employee profile not found.')
            return redirect('employees:dashboard')

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f'Employee {employee.name} updated successfully.')
            return redirect('employees:employee_detail', nip=employee.nip)
    else:
        form = EmployeeForm(instance=employee)

    context = {
        'form': form,
        'employee': employee,
        'title': f'Edit Employee: {employee.name}',
    }
    return render(request, 'employees/employee_form.html', context)


@login_required
def employee_list(request):
    """List all employees with search and filter functionality."""
    # Check permissions - regular employees should not access employee list
    if not request.user.is_superuser and not request.user.is_staff:
        from django.contrib import messages
        messages.error(request, 'You do not have permission to view the employee list.')
        return redirect('employees:dashboard')

    form = EmployeeSearchForm(request.GET)
    employees = Employee.objects.select_related('department').all()

    if form.is_valid():
        search = form.cleaned_data.get('search')
        department = form.cleaned_data.get('department')
        status = form.cleaned_data.get('status')

        if search:
            employees = employees.filter(
                Q(name__icontains=search) |
                Q(nip__icontains=search) |
                Q(position__icontains=search)
            )
        if department:
            employees = employees.filter(department=department)
        if status:
            employees = employees.filter(status=status)

    # Pagination
    paginator = Paginator(employees, 10)  # 10 employees per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'form': form,
        'page_obj': page_obj,
        'total_count': employees.count(),
    }
    return render(request, 'employees/employee_list.html', context)


@login_required
def goal_list(request):
    """List all goals with filtering options."""
    # Check permissions - regular employees can only see their own goals
    if not request.user.is_superuser and not request.user.is_staff:
        try:
            user_employee = Employee.objects.get(nip=request.user.username)
            goals = Goal.objects.filter(employee=user_employee).select_related('employee', 'created_by')
        except Employee.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'Employee profile not found.')
            return redirect('employees:dashboard')
    else:
        goals = Goal.objects.select_related('employee', 'created_by').all()

    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        goals = goals.filter(status=status_filter)

    # Filter by employee if provided (only for staff/admin)
    if request.user.is_superuser or request.user.is_staff:
        employee_filter = request.GET.get('employee')
        if employee_filter:
            goals = goals.filter(employee__nip=employee_filter)

    paginator = Paginator(goals, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'status_choices': Goal.STATUS_CHOICES,
    }
    return render(request, 'employees/goal_list.html', context)


@login_required
def goal_create(request, nip=None):
    """Create a new goal for an employee."""
    employee = None
    if nip:
        employee = get_object_or_404(Employee, nip=nip)

    # Check permissions
    if not request.user.is_superuser and not request.user.is_staff:
        # Regular employees can only create goals for themselves
        try:
            user_employee = Employee.objects.get(nip=request.user.username)
            if employee and employee.nip != user_employee.nip:
                from django.contrib import messages
                messages.error(request, 'You can only create goals for yourself.')
                return redirect('employees:goal_create', nip=user_employee.nip)
            employee = user_employee
        except Employee.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'Employee profile not found.')
            return redirect('employees:dashboard')

    if request.method == 'POST':
        form = GoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            if employee:
                goal.employee = employee
            # Set created_by to the current user's employee record
            try:
                goal.created_by = Employee.objects.get(nip=request.user.username)
            except Employee.DoesNotExist:
                goal.created_by = None
            goal.save()
            messages.success(request, 'Goal created successfully.')
            return redirect('employees:goal_list')
    else:
        form = GoalForm()
        if employee:
            form.initial['employee'] = employee

    context = {
        'form': form,
        'employee': employee,
    }
    return render(request, 'employees/goal_form.html', context)


@login_required
def goal_update(request, goal_id):
    """Update an existing goal."""
    goal = get_object_or_404(Goal, id=goal_id)

    # Check permissions
    if not request.user.is_superuser and not request.user.is_staff:
        # Regular employees can only update their own goals
        try:
            user_employee = Employee.objects.get(nip=request.user.username)
            if goal.employee.nip != user_employee.nip:
                from django.contrib import messages
                messages.error(request, 'You can only update your own goals.')
                return redirect('employees:goal_list')
        except Employee.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'Employee profile not found.')
            return redirect('employees:dashboard')

    if request.method == 'POST':
        form = GoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
            messages.success(request, 'Goal updated successfully.')
            return redirect('employees:goal_list')
    else:
        form = GoalForm(instance=goal)

    context = {
        'form': form,
        'goal': goal,
    }
    return render(request, 'employees/goal_form.html', context)


@login_required
def goal_delete(request, goal_id):
    """Delete a goal."""
    goal = get_object_or_404(Goal, id=goal_id)

    # Check permissions
    if not request.user.is_superuser and not request.user.is_staff:
        # Regular employees can only delete their own goals
        try:
            user_employee = Employee.objects.get(nip=request.user.username)
            if goal.employee.nip != user_employee.nip:
                from django.contrib import messages
                messages.error(request, 'You can only delete your own goals.')
                return redirect('employees:goal_list')
        except Employee.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'Employee profile not found.')
            return redirect('employees:dashboard')

    if request.method == 'POST':
        goal.delete()
        messages.success(request, 'Goal deleted successfully.')
        return redirect('employees:goal_list')

    context = {
        'goal': goal,
    }
    return render(request, 'employees/goal_confirm_delete.html', context)


@login_required
def analytics(request):
    """Advanced analytics dashboard."""
    # Check permissions - regular employees should not access analytics
    if not request.user.is_superuser and not request.user.is_staff:
        from django.contrib import messages
        messages.error(request, 'You do not have permission to view analytics.')
        return redirect('employees:dashboard')

    # Department performance comparison
    dept_performance = (
        Performance.objects
        .select_related('employee__department')
        .values('employee__department__name')
        .annotate(
            avg_attendance=Avg('attendance'),
            avg_task=Avg('task_completion'),
            avg_quality=Avg('quality_of_work'),
            employee_count=Count('employee', distinct=True)
        )
        .order_by('-avg_attendance')
    )

    # Employee status distribution
    status_distribution = (
        Employee.objects
        .values('status')
        .annotate(count=Count('status'))
        .order_by('status')
    )

    # Goal completion rates
    goal_stats = (
        Goal.objects
        .values('status')
        .annotate(count=Count('status'))
        .order_by('status')
    )

    # Convert querysets to lists for JSON serialization
    dept_performance_list = list(dept_performance)
    status_distribution_list = list(status_distribution)
    goal_stats_list = list(goal_stats)

    context = {
        'dept_performance': dept_performance_list,
        'status_distribution': status_distribution_list,
        'goal_stats': goal_stats_list,
    }
    return render(request, 'employees/analytics.html', context)


@login_required
def department_list(request):
    """List all departments. Restricted to staff/admin users."""
    if not request.user.is_superuser and not request.user.is_staff:
        messages.error(request, 'You do not have permission to view departments.')
        return redirect('employees:dashboard')

    departments = Department.objects.annotate(
        employee_count=Count('employee')
    ).order_by('name')

    context = {
        'departments': departments,
    }
    return render(request, 'employees/department_list.html', context)


@login_required
def department_detail(request, dept_id):
    """Display detailed department information. Restricted to staff/admin users."""
    if not request.user.is_superuser and not request.user.is_staff:
        messages.error(request, 'You do not have permission to view department details.')
        return redirect('employees:dashboard')

    department = get_object_or_404(Department, id=dept_id)
    employees = Employee.objects.filter(department=department).select_related()

    # Department statistics
    dept_stats = {
        'total_employees': employees.count(),
        'active_employees': employees.filter(status='ACTIVE').count(),
        'inactive_employees': employees.filter(status='INACTIVE').count(),
        'on_leave_employees': employees.filter(status='ON_LEAVE').count(),
    }

    context = {
        'department': department,
        'employees': employees,
        'dept_stats': dept_stats,
    }
    return render(request, 'employees/department_detail.html', context)


@login_required
def department_create(request):
    """Create a new department. Restricted to staff/admin users."""
    if not request.user.is_superuser and not request.user.is_staff:
        messages.error(request, 'You do not have permission to create departments.')
        return redirect('employees:dashboard')

    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            department = form.save()
            messages.success(request, f'Department "{department.name}" created successfully.')
            return redirect('employees:department_detail', dept_id=department.id)
    else:
        form = DepartmentForm()

    context = {
        'form': form,
        'title': 'Tambah Departemen Baru',
    }
    return render(request, 'employees/department_form.html', context)


@login_required
def department_update(request, dept_id):
    """Update an existing department. Restricted to staff/admin users."""
    if not request.user.is_superuser and not request.user.is_staff:
        messages.error(request, 'You do not have permission to edit departments.')
        return redirect('employees:dashboard')

    department = get_object_or_404(Department, id=dept_id)

    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, f'Department "{department.name}" updated successfully.')
            return redirect('employees:department_detail', dept_id=department.id)
    else:
        form = DepartmentForm(instance=department)

    context = {
        'form': form,
        'department': department,
        'title': f'Edit Department: {department.name}',
    }
    return render(request, 'employees/department_form.html', context)


@login_required
def department_delete(request, dept_id):
    """Delete a department. Only allowed if no employees are assigned. Restricted to staff/admin users."""
    if not request.user.is_superuser and not request.user.is_staff:
        messages.error(request, 'You do not have permission to delete departments.')
        return redirect('employees:dashboard')

    department = get_object_or_404(Department, id=dept_id)

    # Check if department has employees
    employee_count = Employee.objects.filter(department=department).count()
    if employee_count > 0:
        messages.error(request, f'Cannot delete department "{department.name}" because it has {employee_count} employee(s) assigned to it.')
        return redirect('employees:department_detail', dept_id=department.id)

    if request.method == 'POST':
        department_name = department.name
        department.delete()
        messages.success(request, f'Department "{department_name}" deleted successfully.')
        return redirect('employees:department_list')

    context = {
        'department': department,
        'employee_count': employee_count,
    }
    return render(request, 'employees/department_confirm_delete.html', context)


# ─── SAW (Simple Additive Weighting) ────────────────────────────────────────

def _get_performance_queryset(period, department_id=None):
    """Filter Performance records by period and department."""
    qs = Performance.objects.select_related('employee', 'employee__department')
    today = date.today()

    if period == 'this_year':
        qs = qs.filter(evaluation_date__year=today.year)
    elif period == 'last_year':
        qs = qs.filter(evaluation_date__year=today.year - 1)
    elif period == 'semester1':
        qs = qs.filter(evaluation_date__year=today.year, evaluation_date__month__lte=6)
    elif period == 'semester2':
        qs = qs.filter(evaluation_date__year=today.year, evaluation_date__month__gte=7)

    if department_id:
        qs = qs.filter(employee__department_id=department_id)

    return qs


def _calculate_saw(performance_qs, criteria):
    """
    Run SAW calculation.
    Returns list of dicts sorted by saw_score desc, plus normalization detail.
    """
    if not criteria:
        return []

    # Aggregate average scores per employee
    from django.db.models import Avg
    agg_fields = {c.field_name: Avg(c.field_name) for c in criteria}
    rows = (
        performance_qs
        .values('employee__id', 'employee__name', 'employee__nip',
                'employee__position', 'employee__department__name')
        .annotate(**agg_fields)
    )

    if not rows:
        return []

    # Find max value per criterion (for normalization)
    max_vals = {}
    for c in criteria:
        max_vals[c.field_name] = max((r[c.field_name] or 0 for r in rows), default=1) or 1

    results = []
    for r in rows:
        detail_list = []  # ordered list matching criteria order
        saw_score = 0.0
        for c in criteria:
            raw = r[c.field_name] or 0
            normalized = raw / max_vals[c.field_name]
            weighted = normalized * c.weight
            detail_list.append({
                'field_name': c.field_name,
                'name': c.name,
                'raw': round(raw, 2),
                'normalized': round(normalized, 4),
                'weighted': round(weighted, 4),
                'weight': c.weight,
            })
            saw_score += weighted

        results.append({
            'employee_id': r['employee__id'],
            'employee_name': r['employee__name'],
            'employee_nip': r['employee__nip'],
            'employee_position': r['employee__position'],
            'department_name': r['employee__department__name'],
            'detail': detail_list,
            'saw_score': round(saw_score, 4),
            'saw_score_pct': round(saw_score * 100, 2),
        })

    results.sort(key=lambda x: x['saw_score'], reverse=True)
    for i, r in enumerate(results, 1):
        r['rank'] = i

    return results


@login_required
def spk_ranking(request):
    """Main SPK page: SAW ranking of employees."""
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, 'Anda tidak memiliki izin mengakses halaman SPK.')
        return redirect('employees:dashboard')

    filter_form = SAWFilterForm(request.GET or None)
    period = request.GET.get('period', 'all')
    department_id = request.GET.get('department', '')

    criteria = SAWCriteria.objects.all().order_by('field_name')
    total_weight = sum(c.weight for c in criteria)

    perf_qs = _get_performance_queryset(period, department_id if department_id else None)
    results = _calculate_saw(perf_qs, criteria)

    # Recommendation categories
    for r in results:
        s = r['saw_score_pct']
        if s >= 85:
            r['category'] = 'Sangat Baik'
            r['category_class'] = 'badge-success'
        elif s >= 70:
            r['category'] = 'Baik'
            r['category_class'] = 'badge-info'
        elif s >= 55:
            r['category'] = 'Cukup'
            r['category_class'] = 'badge-warning'
        else:
            r['category'] = 'Perlu Pembinaan'
            r['category_class'] = 'badge-danger'

    total_evaluated = len(results)
    top_result = results[0] if results else None

    paginator = Paginator(results, 14)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'results': page_obj.object_list,
        'top_result': top_result,
        'criteria': criteria,
        'total_weight': round(total_weight, 2),
        'filter_form': filter_form,
        'period': period,
        'total_evaluated': total_evaluated,
        'query_params': request.GET.urlencode().replace(f'page={page_number}', '').strip('&'),
    }
    return render(request, 'employees/spk_ranking.html', context)


@login_required
def spk_criteria(request):
    """Manage SAW criteria weights. Superuser only."""
    if not request.user.is_superuser:
        messages.error(request, 'Hanya admin yang dapat mengubah bobot kriteria.')
        return redirect('employees:spk_ranking')

    criteria = SAWCriteria.objects.all().order_by('field_name')
    total_weight = round(sum(c.weight for c in criteria), 4)

    context = {
        'criteria': criteria,
        'total_weight': total_weight,
        'weight_valid': abs(total_weight - 1.0) < 0.01,
    }
    return render(request, 'employees/spk_criteria.html', context)


@login_required
def spk_criteria_edit(request, criteria_id):
    """Edit a single SAW criterion. Superuser only."""
    if not request.user.is_superuser:
        messages.error(request, 'Hanya admin yang dapat mengubah bobot kriteria.')
        return redirect('employees:spk_ranking')

    criterion = get_object_or_404(SAWCriteria, id=criteria_id)
    if request.method == 'POST':
        form = SAWCriteriaForm(request.POST, instance=criterion)
        if form.is_valid():
            form.save()
            messages.success(request, f'Kriteria "{criterion.name}" berhasil diperbarui.')
            return redirect('employees:spk_criteria')
    else:
        form = SAWCriteriaForm(instance=criterion)

    context = {'form': form, 'criterion': criterion}
    return render(request, 'employees/spk_criteria_form.html', context)
