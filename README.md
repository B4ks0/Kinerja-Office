# Kinerja Office - Employee Performance Management System

A comprehensive Django-based web application for managing employee performance, goals, and departmental information in Indonesian language.

## Features

### Core Functionality
- **Employee Management**: Complete CRUD operations for employee records
- **Department Management**: Admin-only department creation, editing, and deletion with employee assignment constraints
- **Goal Tracking**: Employee goal setting and progress monitoring
- **Performance Analytics**: Dashboard with key performance indicators and statistics
- **User Authentication**: Role-based access control (Admin/Staff vs Regular Employees)

### UI/UX Features
- **Indonesian Localization**: Fully translated interface
- **Responsive Design**: Mobile-friendly layout
- **Toast Notifications**: Animated message notifications with auto-dismiss
- **Table-based Lists**: Clean, organized data presentation
- **Welcome Messages**: One-time welcome popup on dashboard

### Admin Features
- **Staff Navigation**: Additional menu items for admins (Employees, Departments, Analytics, Admin Panel)
- **Department Constraints**: Cannot delete departments with assigned employees
- **Employee Statistics**: Department-wise employee status breakdown

## Installation

### Prerequisites
- Python 3.8 or higher
- MySQL Server
- Git

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/B4ks0/Kinerja-Office.git
   cd Kinerja-Office
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup**
   - Create MySQL database named `kinerja_office_db`
   - Update database credentials in `kinerja_office/settings.py` if needed

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Load sample data (optional)**
   ```bash
   python manage.py loaddata seed_data.py
   ```

8. **Run development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Open browser and go to: `http://127.0.0.1:8000`
   - Login with superuser credentials

## Project Structure

```
kinerja_office/
├── employees/                    # Main app
│   ├── models.py                # Database models
│   ├── views.py                 # View functions
│   ├── forms.py                 # Django forms
│   ├── urls.py                  # URL patterns
│   ├── admin.py                 # Admin configuration
│   ├── templates/               # HTML templates
│   └── migrations/              # Database migrations
├── kinerja_office/              # Project settings
│   ├── settings.py              # Django settings
│   ├── urls.py                  # Main URL configuration
│   └── wsgi.py                  # WSGI configuration
├── static/                      # Static files (CSS, JS, images)
├── templates/                   # Global templates
├── requirements.txt             # Python dependencies
├── manage.py                    # Django management script
└── README.md                    # This file
```

## Key Models

- **Employee**: Stores employee information, department, status
- **Department**: Department information with employee relationships
- **PerformanceReview**: Employee performance evaluations
- **Goal**: Employee goals and objectives

## User Roles

### Admin/Staff Users
- Full access to all features
- Can manage employees and departments
- Access to analytics and admin panel
- Can view all employee details

### Regular Employees
- Limited navigation (Dashboard, Goals only)
- Can only view their own profile
- Cannot access employee/department management

## Technologies Used

- **Backend**: Django 5.2.7
- **Database**: MySQL with PyMySQL driver
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with responsive design
- **Authentication**: Django's built-in auth system

## Development Notes

- Language: Indonesian (id-id)
- Timezone: Asia/Jakarta
- Database: UTF8MB4 charset for Unicode support
- Static files served via Django's staticfiles app

## Deployment

For production deployment:
1. Set `DEBUG = False` in settings.py
2. Configure proper `ALLOWED_HOSTS`
3. Set secure `SECRET_KEY`
4. Use production-grade database
5. Configure static file serving
6. Set up proper logging

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and test thoroughly
4. Submit a pull request

## License

This project is licensed under the MIT License.
