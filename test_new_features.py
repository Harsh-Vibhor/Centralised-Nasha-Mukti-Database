#!/usr/bin/env python
"""
Test script to verify the new features:
1. Staff Management (Admin)
2. Appointments System (User, Staff, Admin)
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cnmd_project.settings')
django.setup()

from django.contrib.auth.models import User
from centers.models import Staff, Center, Appointment
from datetime import datetime, timedelta

def test_staff_management():
    """Test staff management features"""
    print("\n" + "="*60)
    print("TESTING STAFF MANAGEMENT")
    print("="*60)
    
    # List all staff members
    staff_members = Staff.objects.select_related('user', 'center').all()
    print(f"\n✓ Total Staff Members: {staff_members.count()}")
    
    for staff in staff_members:
        center_name = staff.center.name if staff.center else "Not Assigned"
        print(f"  - {staff.user.username} ({staff.get_role_display()}) → {center_name}")
    
    # Check if staff can be assigned to centers
    centers = Center.objects.all()
    print(f"\n✓ Total Centers Available: {centers.count()}")
    for center in centers:
        print(f"  - {center.name} ({center.get_state_display()})")
    
    return True

def test_appointment_model():
    """Test appointment model and relationships"""
    print("\n" + "="*60)
    print("TESTING APPOINTMENT MODEL")
    print("="*60)
    
    # Check if Appointment model exists and has correct fields
    print("\n✓ Appointment Model Fields:")
    fields = ['user', 'center', 'appointment_date', 'status', 'notes', 'created_at', 'updated_at']
    for field in fields:
        if hasattr(Appointment, field):
            print(f"  ✓ {field}")
        else:
            print(f"  ✗ {field} - MISSING!")
            return False
    
    # Check status choices
    print("\n✓ Appointment Status Choices:")
    for choice in Appointment.STATUS_CHOICES:
        print(f"  - {choice[0]}: {choice[1]}")
    
    return True

def test_appointment_creation():
    """Test creating appointments"""
    print("\n" + "="*60)
    print("TESTING APPOINTMENT CREATION")
    print("="*60)
    
    # Get a user with USER role
    try:
        user_staff = Staff.objects.filter(role='USER').first()
        if not user_staff:
            print("\n⚠ No USER role found. Creating test user...")
            test_user = User.objects.create_user(username='testuser', password='testpass123')
            user_staff = Staff.objects.create(user=test_user, role='USER')
            print(f"✓ Created test user: {test_user.username}")
        
        user = user_staff.user
        print(f"\n✓ Using user: {user.username} ({user_staff.get_role_display()})")
        
        # Get a center
        center = Center.objects.first()
        if not center:
            print("\n✗ No centers available for testing!")
            return False
        
        print(f"✓ Using center: {center.name}")
        
        # Create a test appointment
        appointment_date = datetime.now() + timedelta(days=7)
        appointment = Appointment.objects.create(
            user=user,
            center=center,
            appointment_date=appointment_date,
            status='PENDING',
            notes='Test appointment for verification'
        )
        
        print(f"\n✓ Created test appointment:")
        print(f"  - ID: {appointment.id}")
        print(f"  - User: {appointment.user.username}")
        print(f"  - Center: {appointment.center.name}")
        print(f"  - Date: {appointment.appointment_date.strftime('%Y-%m-%d %H:%M')}")
        print(f"  - Status: {appointment.get_status_display()}")
        
        # Test status transitions
        print("\n✓ Testing status transitions:")
        appointment.status = 'APPROVED'
        appointment.save()
        print(f"  - Changed to: {appointment.get_status_display()}")
        
        appointment.status = 'COMPLETED'
        appointment.save()
        print(f"  - Changed to: {appointment.get_status_display()}")
        
        # Clean up test appointment
        appointment.delete()
        print("\n✓ Test appointment cleaned up")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error creating appointment: {e}")
        return False

def test_appointment_queries():
    """Test appointment queries and filtering"""
    print("\n" + "="*60)
    print("TESTING APPOINTMENT QUERIES")
    print("="*60)
    
    total_appointments = Appointment.objects.count()
    print(f"\n✓ Total Appointments: {total_appointments}")
    
    if total_appointments > 0:
        # Count by status
        for status_code, status_name in Appointment.STATUS_CHOICES:
            count = Appointment.objects.filter(status=status_code).count()
            print(f"  - {status_name}: {count}")
        
        # Recent appointments
        recent = Appointment.objects.order_by('-created_at')[:5]
        print(f"\n✓ Recent Appointments:")
        for apt in recent:
            print(f"  - {apt.user.username} → {apt.center.name} ({apt.get_status_display()})")
    else:
        print("  (No appointments in database)")
    
    return True

def test_url_patterns():
    """Test that all new URL patterns are registered"""
    print("\n" + "="*60)
    print("TESTING URL PATTERNS")
    print("="*60)
    
    from django.urls import reverse
    
    urls_to_test = [
        ('manage_staff', 'Staff Management'),
        ('appointments_list', 'Appointments List'),
        ('make_appointment', 'Make Appointment'),
        ('user_information', 'User Information'),
    ]
    
    print("\n✓ Checking URL patterns:")
    for url_name, description in urls_to_test:
        try:
            url = reverse(url_name)
            print(f"  ✓ {description}: {url}")
        except Exception as e:
            print(f"  ✗ {description}: ERROR - {e}")
            return False
    
    return True

def test_templates():
    """Test that all new templates exist"""
    print("\n" + "="*60)
    print("TESTING TEMPLATES")
    print("="*60)
    
    import os
    
    templates_to_check = [
        'templates/centers/manage_staff.html',
        'templates/centers/assign_staff_center.html',
        'templates/centers/make_appointment.html',
        'templates/centers/user_information.html',
        'templates/centers/cancel_appointment.html',
        'templates/centers/appointments_list.html',
    ]
    
    print("\n✓ Checking templates:")
    all_exist = True
    for template in templates_to_check:
        if os.path.exists(template):
            print(f"  ✓ {template}")
        else:
            print(f"  ✗ {template} - NOT FOUND!")
            all_exist = False
    
    return all_exist

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("NEW FEATURES VERIFICATION TEST")
    print("="*60)
    
    tests = [
        ("Staff Management", test_staff_management),
        ("Appointment Model", test_appointment_model),
        ("Appointment Creation", test_appointment_creation),
        ("Appointment Queries", test_appointment_queries),
        ("URL Patterns", test_url_patterns),
        ("Templates", test_templates),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{status}: {test_name}")
    
    print(f"\n{'='*60}")
    print(f"TOTAL: {passed}/{total} tests passed")
    print(f"{'='*60}\n")
    
    if passed == total:
        print("🎉 All tests passed! New features are working correctly.")
        return 0
    else:
        print("⚠ Some tests failed. Please review the output above.")
        return 1

if __name__ == '__main__':
    exit(main())

