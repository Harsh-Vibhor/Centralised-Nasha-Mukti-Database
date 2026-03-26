"""
Data cleanup script to remove center assignments from USER role accounts.
Users should select centers via appointments, not direct assignment.
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cnmd_project.settings')
django.setup()

from centers.models import Staff

def cleanup_user_centers():
    """Remove center assignments from all USER role accounts"""
    
    # Find all users with USER role who have a center assigned
    users_with_centers = Staff.objects.filter(role='USER', center__isnull=False)
    
    count = users_with_centers.count()
    
    if count == 0:
        print("✓ No USER accounts with center assignments found. Database is clean.")
        return
    
    print(f"Found {count} USER account(s) with center assignments:")
    print("-" * 60)
    
    for staff in users_with_centers:
        print(f"  • {staff.user.username} (Role: {staff.get_role_display()}) - Center: {staff.center.name}")
    
    print("-" * 60)
    print("\nRemoving center assignments from USER accounts...")
    
    # Update all USER accounts to have no center
    updated = users_with_centers.update(center=None)
    
    print(f"✓ Successfully removed center assignments from {updated} USER account(s).")
    print("\nUsers will now select their centers via appointments.")

if __name__ == '__main__':
    print("=" * 60)
    print("USER CENTER ASSIGNMENT CLEANUP SCRIPT")
    print("=" * 60)
    print()
    
    cleanup_user_centers()
    
    print()
    print("=" * 60)
    print("CLEANUP COMPLETE")
    print("=" * 60)

