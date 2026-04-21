from django import forms
from .models import Goal, Employee, Department, SAWCriteria

class GoalForm(forms.ModelForm):
    employee = forms.ModelChoiceField(
        queryset=Employee.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )

    class Meta:
        model = Goal
        fields = ['employee', 'title', 'description', 'target_date', 'status', 'progress_percentage']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter goal title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe the goal'}),
            'target_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'progress_percentage': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
        }

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['nip', 'name', 'department', 'position', 'rank', 'email', 'phone', 'status', 'join_date']
        widgets = {
            'nip': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter NIP'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter full name'}),
            'department': forms.Select(attrs={'class': 'form-control'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter position'}),
            'rank': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter rank/pangkat'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone number'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'join_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

class EmployeeSearchForm(forms.Form):
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by name, NIP, or position...'
        })
    )
    department = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="All Departments",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'All Status')] + list(Employee.EMPLOYMENT_STATUS),
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Department, Employee
        self.fields['department'].queryset = Department.objects.all()

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter department name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe the department'}),
        }

class SAWCriteriaForm(forms.ModelForm):
    class Meta:
        model = SAWCriteria
        fields = ['name', 'field_name', 'weight', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama kriteria'}),
            'field_name': forms.Select(attrs={'class': 'form-control'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'max': '1', 'placeholder': '0.00 - 1.00'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

class SAWFilterForm(forms.Form):
    PERIOD_CHOICES = [
        ('all', 'Semua Periode'),
        ('this_year', 'Tahun Ini'),
        ('last_year', 'Tahun Lalu'),
        ('semester1', 'Semester I (Jan-Jun)'),
        ('semester2', 'Semester II (Jul-Des)'),
    ]
    period = forms.ChoiceField(
        choices=PERIOD_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    department = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Semua Departemen",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].queryset = Department.objects.all()

