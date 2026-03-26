# Centralised Nasha Mukti Database (CNMD)

A Django web application for managing a centralized database of Nasha Mukti (De-addiction) centers with role-based authentication.

## Project Structure

```
DjangoProject/
├── manage.py
├── centers/                    # Main app for centers management
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py            # Center and Staff models
│   ├── signals.py           # Auto-create staff profiles
│   ├── decorators.py        # Role-based decorators
│   ├── context_processors.py # Template context
│   ├── tests.py
│   ├── urls.py
│   ├── views.py             # Authentication and dashboard views
│   └── __init__.py
├── cnmd_project/            # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── templates/
│   └── centers/
│       ├── base.html
│       ├── home.html
│       ├── role_selection.html
│       ├── admin_login.html
│       ├── staff_login.html
│       ├── user_login.html
│       ├── admin_dashboard.html
│       ├── staff_dashboard.html
│       └── user_dashboard.html
├── static/                  # Static files (CSS, JS, images)
└── db.sqlite3               # SQLite database
```

## Models

### Center
- **name**: Center name
- **address**: Physical address
- **phone**: Contact phone
- **email**: Contact email
- **capacity**: Maximum capacity
- **created_at**, **updated_at**: Timestamps

### Staff
- **user**: OneToOne relationship with Django User
- **role**: ADMIN, CENTER_STAFF, or USER
- **center**: ForeignKey to Center (nullable)
- **phone**: Contact phone
- **created_at**, **updated_at**: Timestamps

## Features

### Authentication System
- **Role Selection** at `/login/`
- **Role-Specific Login Pages**:
  - `/login/admin/` - Admin login
  - `/login/staff/` - Center Staff login
  - `/login/user/` - User login

### Dashboards
Each role has a dedicated dashboard with simple welcome messages:
- **Admin Dashboard** (`/admin-dashboard/`) - Shows "Welcome Admin"
- **Staff Dashboard** (`/staff-dashboard/`) - Shows "Welcome Staff"
- **User Dashboard** (`/user-dashboard/`) - Shows "Welcome User"

### Security
- Role-based access control with validation decorators (@admin_required, @staff_required, @user_required)
- Only users with matching roles can access their dashboards
- Unauthorized access redirects to `/login/`
- Invalid role selection shows error: "Invalid role selection for this user."

### Navigation
- Logout link appears in navbar when user is authenticated
- Login link appears when user is not authenticated

## URL Configuration

- `/` - Homepage
- `/login/` - Role selection page
- `/login/admin/` - Admin login
- `/login/staff/` - Center Staff login
- `/login/user/` - User login
- `/logout/` - Logout
- `/admin-dashboard/` - Admin dashboard
- `/staff-dashboard/` - Staff dashboard
- `/user-dashboard/` - User dashboard
- `/admin/` - Django admin interface

## Setup Instructions

### 1. Create Superuser
```bash
python manage.py createsuperuser
```

### 2. Auto-Creation of Staff Profiles
Staff profiles are **automatically created** when users are created:
- Superusers → ADMIN role
- Regular users → CENTER_STAFF role

### 3. Create Test Users (Optional)
Create additional users through Django admin at `/admin/auth/user/add/`

Note: When you create a user, a staff profile is automatically created. You can then:
1. Go to `/admin/centers/staff/`
2. Edit the staff profile
3. Change the role if needed:
   - ADMIN
   - CENTER_STAFF (assign to a center)
   - USER

### 4. Test the Authentication Flow
1. Visit `http://127.0.0.1:8000/login/`
2. Select a role (Admin, Staff, or User)
3. Login with credentials
4. You'll be redirected to the appropriate dashboard:
   - Admin → "Welcome Admin"
   - Staff → "Welcome Staff"
   - User → "Welcome User"

## Running the Server

To start the development server:

```bash
python manage.py runserver
```

Then visit `http://127.0.0.1:8000/` in your browser.

## Testing the Authentication Flow

1. Visit `http://127.0.0.1:8000/login/`
2. Select a role (Admin, Staff, or User)
3. Login with username and password
4. If role matches user's profile → Redirected to appropriate dashboard
5. If role doesn't match → Error: "Invalid role selection for this user."
6. Try accessing a different role's dashboard → Redirected to `/login/`

## Configuration

### Settings
- **Database**: SQLite
- **Apps**: Centers app added to INSTALLED_APPS
- **Templates**: Configured to use `templates/` directory
- **Static Files**: Configured to use `static/` directory
- **Authentication**: Django's built-in authentication system
