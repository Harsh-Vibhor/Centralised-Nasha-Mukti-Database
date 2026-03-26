"""
Verification script to check that USER role accounts have no center assignments
and that the system is working correctly.
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cnmd_project.settings')
django.setup()

from centers.models import Staff, Appointment
from django.contrib.auth.models import User

def verify_user_center_assignments():
    """Verify that USER role accounts have no center assignments"""
    
    print("=" * 70)
    print("USER CENTER ASSIGNMENT VERIFICATION")
    print("=" * 70)
    print()
    
    # Check 1: Verify no USER accounts have center assignments
    print("CHECK 1: Verifying USER accounts have no center assignments...")
    print("-" * 70)
    
    users_with_centers = Staff.objects.filter(role='USER', center__isnull=False)
    
    if users_with_centers.count() == 0:
        print("✓ PASS: No USER accounts have center assignments")
    else:
        print(f"✗ FAIL: Found {users_with_centers.count()} USER account(s) with center assignments:")
        for staff in users_with_centers:
            print(f"  • {staff.user.username} - Center: {staff.center.name}")
    
    print()
    
    # Check 2: Show all users and their roles
    print("CHECK 2: Current user roles and center assignments...")
    print("-" * 70)
    
    all_staff = Staff.objects.select_related('user', 'center').all()
    
    for staff in all_staff:
        center_info = staff.center.name if staff.center else "None"
        print(f"  • {staff.user.username:15} | Role: {staff.get_role_display():15} | Center: {center_info}")
    
    print()
    
    # Check 3: Show USER accounts with appointments
    print("CHECK 3: USER accounts with appointments...")
    print("-" * 70)
    
    user_accounts = Staff.objects.filter(role='USER').select_related('user')
    
    for staff in user_accounts:
        appointments = Appointment.objects.filter(user=staff.user).select_related('center')
        
        if appointments.exists():
            print(f"\n  User: {staff.user.username}")
            print(f"  Total Appointments: {appointments.count()}")
            
            # Show latest active appointment
            latest_active = appointments.filter(status__in=['PENDING', 'APPROVED']).order_by('-appointment_date').first()
            if latest_active:
                print(f"  Latest Active Appointment: {latest_active.center.name} ({latest_active.get_status_display()})")
            else:
                print(f"  Latest Active Appointment: None")
            
            # Show all appointments
            print(f"  All Appointments:")
            for apt in appointments.order_by('-appointment_date'):
                print(f"    - {apt.center.name} | {apt.appointment_date.strftime('%Y-%m-%d')} | {apt.get_status_display()}")
        else:
            print(f"\n  User: {staff.user.username}")
            print(f"  Total Appointments: 0")
            print(f"  Status: No appointments scheduled")
    
    print()
    
    # Check 4: Verify CENTER_STAFF have center assignments
    print("CHECK 4: Verifying CENTER_STAFF have center assignments...")
    print("-" * 70)
    
    staff_accounts = Staff.objects.filter(role='CENTER_STAFF')
    
    if staff_accounts.count() == 0:
        print("  No CENTER_STAFF accounts found")
    else:
        staff_without_center = staff_accounts.filter(center__isnull=True)
        staff_with_center = staff_accounts.filter(center__isnull=False)
        
        print(f"  Total CENTER_STAFF accounts: {staff_accounts.count()}")
        print(f"  With center assignment: {staff_with_center.count()}")
        print(f"  Without center assignment: {staff_without_center.count()}")
        
        if staff_without_center.count() > 0:
            print("\n  ⚠ WARNING: The following CENTER_STAFF accounts have no center:")
            for staff in staff_without_center:
                print(f"    • {staff.user.username}")
    
    print()
    print("=" * 70)
    print("VERIFICATION COMPLETE")
    print("=" * 70)

if __name__ == '__main__':
    verify_user_center_assignments()

