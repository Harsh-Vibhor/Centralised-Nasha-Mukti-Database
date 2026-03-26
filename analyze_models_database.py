"""
Complete Analysis of Django Models and Database Storage
This script provides detailed information about all models and their SQLite storage.
"""

import os
import django
import sqlite3

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cnmd_project.settings')
django.setup()

from django.contrib.auth.models import User
from centers.models import Center, Staff, Appointment
from django.db import connection

print("=" * 80)
print("DJANGO MODELS AND DATABASE STORAGE ANALYSIS")
print("=" * 80)

# ============================================================================
# PART 1: MODELS OVERVIEW
# ============================================================================
print("\n📊 TOTAL MODELS IN THE PROJECT")
print("-" * 80)

models_list = [
    ("User", "Django Built-in", "django.contrib.auth.models"),
    ("Center", "Custom Model", "centers.models"),
    ("Staff", "Custom Model", "centers.models"),
    ("Appointment", "Custom Model", "centers.models"),
]

print(f"\n{'Model Name':<20} {'Type':<20} {'Location':<40}")
print("-" * 80)
for model_name, model_type, location in models_list:
    print(f"{model_name:<20} {model_type:<20} {location:<40}")

print(f"\n✓ Total Models: {len(models_list)}")
print(f"  - Built-in Models: 1 (User)")
print(f"  - Custom Models: 3 (Center, Staff, Appointment)")

# ============================================================================
# PART 2: DATABASE TABLE MAPPING
# ============================================================================
print("\n" + "=" * 80)
print("DATABASE TABLE MAPPING (SQLite)")
print("=" * 80)

table_mapping = [
    ("User", "auth_user", "Django's default user authentication table"),
    ("Center", "centers_center", "Stores Nasha Mukti center information"),
    ("Staff", "centers_staff", "Stores staff profiles with roles and center assignments"),
    ("Appointment", "centers_appointment", "Stores user appointments at centers"),
]

print(f"\n{'Django Model':<20} {'SQLite Table':<30} {'Description':<30}")
print("-" * 80)
for model, table, desc in table_mapping:
    print(f"{model:<20} {table:<30} {desc:<30}")

# ============================================================================
# PART 3: DETAILED MODEL STRUCTURE
# ============================================================================
print("\n" + "=" * 80)
print("MODEL 1: USER (Django Built-in)")
print("=" * 80)
print("Table Name: auth_user")
print("Purpose: User authentication and basic user information")
print("\nFields:")
print("  - id (AutoField, Primary Key)")
print("  - username (CharField, max_length=150, unique)")
print("  - first_name (CharField, max_length=150)")
print("  - last_name (CharField, max_length=150)")
print("  - email (EmailField, max_length=254)")
print("  - password (CharField, max_length=128, hashed)")
print("  - is_staff (BooleanField, default=False)")
print("  - is_active (BooleanField, default=True)")
print("  - is_superuser (BooleanField, default=False)")
print("  - last_login (DateTimeField, nullable)")
print("  - date_joined (DateTimeField, auto_now_add)")

print("\nRelationships:")
print("  - OneToOne → Staff (via staff_profile)")
print("  - OneToMany → Appointment (via appointments)")

print("\nCurrent Data:")
users = User.objects.all()
print(f"  Total Users: {users.count()}")
for user in users:
    print(f"    - {user.username} (ID: {user.id}, Email: {user.email or 'N/A'})")

# ============================================================================
print("\n" + "=" * 80)
print("MODEL 2: CENTER (Custom Model)")
print("=" * 80)
print("Table Name: centers_center")
print("Purpose: Store information about Nasha Mukti de-addiction centers")
print("\nFields:")
print("  - id (AutoField, Primary Key)")
print("  - name (CharField, max_length=200)")
print("  - address (TextField)")
print("  - state (CharField, max_length=3, choices=INDIAN_STATES)")
print("  - contact_number (CharField, max_length=20)")
print("  - capacity (IntegerField, default=0, nullable)")
print("  - created_at (DateTimeField, auto_now_add)")

print("\nRelationships:")
print("  - OneToMany → Staff (via center field)")
print("  - OneToMany → Appointment (via appointments)")

print("\nCurrent Data:")
centers = Center.objects.all()
print(f"  Total Centers: {centers.count()}")
for center in centers:
    staff_count = Staff.objects.filter(center=center, role='CENTER_STAFF').count()
    appointment_count = Appointment.objects.filter(center=center).count()
    print(f"    - {center.name}")
    print(f"      State: {center.get_state_display()}")
    print(f"      Capacity: {center.capacity}")
    print(f"      Staff Assigned: {staff_count}")
    print(f"      Total Appointments: {appointment_count}")

# ============================================================================
print("\n" + "=" * 80)
print("MODEL 3: STAFF (Custom Model)")
print("=" * 80)
print("Table Name: centers_staff")
print("Purpose: Store staff profiles with roles and center assignments")
print("\nFields:")
print("  - id (AutoField, Primary Key)")
print("  - user_id (OneToOneField → User, Foreign Key)")
print("  - role (CharField, max_length=20, choices=ROLE_CHOICES)")
print("    Choices: ADMIN, CENTER_STAFF, USER")
print("  - center_id (ForeignKey → Center, nullable, on_delete=SET_NULL)")
print("  - phone (CharField, max_length=20, blank=True)")
print("  - created_at (DateTimeField, auto_now_add)")
print("  - updated_at (DateTimeField, auto_now)")

print("\nRelationships:")
print("  - OneToOne → User (via user field)")
print("  - ManyToOne → Center (via center field)")

print("\nCurrent Data:")
staff_profiles = Staff.objects.all().select_related('user', 'center')
print(f"  Total Staff Profiles: {staff_profiles.count()}")

role_counts = {
    'ADMIN': Staff.objects.filter(role='ADMIN').count(),
    'CENTER_STAFF': Staff.objects.filter(role='CENTER_STAFF').count(),
    'USER': Staff.objects.filter(role='USER').count(),
}
print(f"\n  By Role:")
print(f"    - ADMIN: {role_counts['ADMIN']}")
print(f"    - CENTER_STAFF: {role_counts['CENTER_STAFF']}")
print(f"    - USER: {role_counts['USER']}")

print(f"\n  Details:")
for staff in staff_profiles:
    center_name = staff.center.name if staff.center else "Not Assigned"
    print(f"    - {staff.user.username} | Role: {staff.get_role_display()} | Center: {center_name}")

# ============================================================================
print("\n" + "=" * 80)
print("MODEL 4: APPOINTMENT (Custom Model)")
print("=" * 80)
print("Table Name: centers_appointment")
print("Purpose: Store user appointments at de-addiction centers")
print("\nFields:")
print("  - id (AutoField, Primary Key)")
print("  - user_id (ForeignKey → User, on_delete=CASCADE)")
print("  - center_id (ForeignKey → Center, on_delete=CASCADE)")
print("  - appointment_date (DateTimeField)")
print("  - status (CharField, max_length=20, choices=STATUS_CHOICES, default='PENDING')")
print("    Choices: PENDING, APPROVED, COMPLETED, CANCELLED")
print("  - notes (TextField, blank=True)")
print("  - created_at (DateTimeField, auto_now_add)")
print("  - updated_at (DateTimeField, auto_now)")

print("\nRelationships:")
print("  - ManyToOne → User (via user field)")
print("  - ManyToOne → Center (via center field)")

print("\nCurrent Data:")
appointments = Appointment.objects.all().select_related('user', 'center')
print(f"  Total Appointments: {appointments.count()}")

status_counts = {
    'PENDING': Appointment.objects.filter(status='PENDING').count(),
    'APPROVED': Appointment.objects.filter(status='APPROVED').count(),
    'COMPLETED': Appointment.objects.filter(status='COMPLETED').count(),
    'CANCELLED': Appointment.objects.filter(status='CANCELLED').count(),
}
print(f"\n  By Status:")
print(f"    - PENDING: {status_counts['PENDING']}")
print(f"    - APPROVED: {status_counts['APPROVED']}")
print(f"    - COMPLETED: {status_counts['COMPLETED']}")
print(f"    - CANCELLED: {status_counts['CANCELLED']}")

print(f"\n  Details:")
for apt in appointments:
    print(f"    - {apt.user.username} → {apt.center.name}")
    print(f"      Date: {apt.appointment_date.strftime('%Y-%m-%d %H:%M')}")
    print(f"      Status: {apt.get_status_display()}")

# ============================================================================
# PART 4: DATABASE FILE INFORMATION
# ============================================================================
print("\n" + "=" * 80)
print("SQLITE DATABASE FILE INFORMATION")
print("=" * 80)

db_path = connection.settings_dict['NAME']
print(f"\nDatabase File: {db_path}")

if os.path.exists(db_path):
    db_size = os.path.getsize(db_path)
    print(f"Database Size: {db_size:,} bytes ({db_size / 1024:.2f} KB)")
    
    # Connect to SQLite and get table info
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = cursor.fetchall()
    
    print(f"\nTotal Tables in Database: {len(tables)}")
    print("\nAll Tables:")
    for table in tables:
        table_name = table[0]
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = cursor.fetchone()[0]
        print(f"  - {table_name:<40} ({row_count} rows)")
    
    conn.close()
else:
    print("Database file not found!")

# ============================================================================
# PART 5: RELATIONSHIPS DIAGRAM
# ============================================================================
print("\n" + "=" * 80)
print("MODEL RELATIONSHIPS DIAGRAM")
print("=" * 80)

print("""
┌─────────────────────────────────────────────────────────────────────┐
│                         DATABASE SCHEMA                             │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│   auth_user      │ (Django Built-in)
│──────────────────│
│ id (PK)          │
│ username         │◄─────────────┐
│ email            │              │ OneToOne
│ password         │              │
│ ...              │              │
└──────────────────┘              │
        │                         │
        │ OneToMany               │
        │                         │
        ▼                         │
┌──────────────────┐      ┌──────────────────┐
│centers_appointment│      │ centers_staff    │
│──────────────────│      │──────────────────│
│ id (PK)          │      │ id (PK)          │
│ user_id (FK)     │      │ user_id (FK)     │───┘
│ center_id (FK)   │──┐   │ role             │
│ appointment_date │  │   │ center_id (FK)   │───┐
│ status           │  │   │ phone            │   │
│ notes            │  │   │ created_at       │   │
│ created_at       │  │   │ updated_at       │   │
│ updated_at       │  │   └──────────────────┘   │
└──────────────────┘  │                          │
                      │   ┌──────────────────┐   │
                      │   │ centers_center   │   │
                      │   │──────────────────│   │
                      └──►│ id (PK)          │◄──┘
                          │ name             │
                          │ address          │
                          │ state            │
                          │ contact_number   │
                          │ capacity         │
                          │ created_at       │
                          └──────────────────┘

RELATIONSHIPS:
• User ←→ Staff (OneToOne via staff_profile)
• User → Appointment (OneToMany via appointments)
• Center → Staff (OneToMany via center)
• Center → Appointment (OneToMany via appointments)
""")

# ============================================================================
# PART 6: SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

print(f"""
✓ Total Models: 4
  1. User (Built-in) → auth_user
  2. Center (Custom) → centers_center
  3. Staff (Custom) → centers_staff
  4. Appointment (Custom) → centers_appointment

✓ Database: SQLite (db.sqlite3)
✓ Location: {db_path}

✓ Current Data:
  - Users: {User.objects.count()}
  - Centers: {Center.objects.count()}
  - Staff Profiles: {Staff.objects.count()}
  - Appointments: {Appointment.objects.count()}

✓ Relationships:
  - User ←→ Staff (OneToOne)
  - User → Appointment (OneToMany)
  - Center → Staff (OneToMany)
  - Center → Appointment (OneToMany)
""")

print("=" * 80)
print("✅ ANALYSIS COMPLETE")
print("=" * 80)

