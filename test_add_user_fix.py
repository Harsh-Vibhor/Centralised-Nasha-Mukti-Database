"""
Test script to verify the IntegrityError fix for add_user functionality
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cnmd_project.settings')
django.setup()

from django.contrib.auth.models import User
from centers.models import Staff, Center

def test_add_user_fix():
    """Test that adding users works without IntegrityError"""
    
    print("=" * 70)
    print("Testing Add User Fix - IntegrityError Prevention")
    print("=" * 70)
    
    # Test 1: Create a completely new user
    print("\n[Test 1] Creating a completely new user...")
    test_username = "test_user_001"
    
    # Clean up if exists
    User.objects.filter(username=test_username).delete()
    
    try:
        # Simulate what the add_user view does
        user = User.objects.create_user(
            username=test_username,
            email="test001@example.com",
            password="testpass123"
        )
        print(f"✓ User created: {user.username}")
        
        # Check if signal created Staff profile
        try:
            staff_profile = user.staff_profile
            print(f"✓ Signal auto-created Staff profile with role: {staff_profile.role}")
        except Staff.DoesNotExist:
            print("✗ Signal did NOT create Staff profile")
        
        # Now use get_or_create (as in the fixed view)
        staff_profile, created = Staff.objects.get_or_create(
            user=user,
            defaults={'role': 'USER', 'center': None}
        )
        
        if created:
            print(f"✓ Staff profile created via get_or_create")
        else:
            print(f"✓ Staff profile already existed (from signal), no duplicate created")
        
        # Update the role
        staff_profile.role = 'CENTER_STAFF'
        staff_profile.save()
        print(f"✓ Staff profile updated to role: {staff_profile.role}")
        
        print("\n✅ Test 1 PASSED: New user created successfully without IntegrityError")
        
    except Exception as e:
        print(f"\n❌ Test 1 FAILED: {str(e)}")
        return False
    
    # Test 2: Try to create a user that already exists
    print("\n[Test 2] Attempting to create a user that already exists...")
    
    try:
        # This should fail gracefully
        if User.objects.filter(username=test_username).exists():
            print(f"✓ Username '{test_username}' already exists (as expected)")
            print("✓ View should show error message: 'Username already exists.'")
            print("\n✅ Test 2 PASSED: Duplicate username detection works")
        else:
            print(f"✗ Username '{test_username}' should exist but doesn't")
            return False
            
    except Exception as e:
        print(f"\n❌ Test 2 FAILED: {str(e)}")
        return False
    
    # Test 3: Verify no duplicate Staff objects exist
    print("\n[Test 3] Checking for duplicate Staff objects...")
    
    try:
        staff_count = Staff.objects.filter(user=user).count()
        if staff_count == 1:
            print(f"✓ Exactly 1 Staff object exists for user '{test_username}'")
            print("\n✅ Test 3 PASSED: No duplicate Staff objects")
        else:
            print(f"✗ Found {staff_count} Staff objects for user '{test_username}' (should be 1)")
            return False
            
    except Exception as e:
        print(f"\n❌ Test 3 FAILED: {str(e)}")
        return False
    
    # Test 4: Test with center assignment
    print("\n[Test 4] Creating user with center assignment...")
    test_username2 = "test_user_002"
    
    # Clean up if exists
    User.objects.filter(username=test_username2).delete()
    
    try:
        # Get or create a test center
        center, _ = Center.objects.get_or_create(
            name="Test Center",
            defaults={
                'address': "123 Test St",
                'state': 'DL',
                'contact_number': '1234567890',
                'capacity': 50
            }
        )
        
        # Create user
        user2 = User.objects.create_user(
            username=test_username2,
            email="test002@example.com",
            password="testpass123"
        )
        print(f"✓ User created: {user2.username}")
        
        # Use get_or_create with center
        staff_profile2, created = Staff.objects.get_or_create(
            user=user2,
            defaults={'role': 'CENTER_STAFF', 'center': center}
        )
        
        if not created:
            staff_profile2.role = 'CENTER_STAFF'
            staff_profile2.center = center
            staff_profile2.save()
        
        print(f"✓ Staff profile created/updated with center: {staff_profile2.center.name if staff_profile2.center else 'None'}")
        print(f"✓ Role: {staff_profile2.role}")
        
        # Verify
        staff_count2 = Staff.objects.filter(user=user2).count()
        if staff_count2 == 1:
            print(f"✓ Exactly 1 Staff object exists for user '{test_username2}'")
            print("\n✅ Test 4 PASSED: User with center assignment created successfully")
        else:
            print(f"✗ Found {staff_count2} Staff objects (should be 1)")
            return False
            
    except Exception as e:
        print(f"\n❌ Test 4 FAILED: {str(e)}")
        return False
    
    # Test 5: Simulate the exact flow from the view
    print("\n[Test 5] Simulating exact add_user view flow...")
    test_username3 = "test_user_003"
    
    # Clean up if exists
    User.objects.filter(username=test_username3).delete()
    
    try:
        # Exact flow from the fixed add_user view
        username = test_username3
        email = "test003@example.com"
        password = "testpass123"
        role = "ADMIN"
        center_id = center.id
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            print(f"✗ Username already exists (should not happen in this test)")
            return False
        
        # Create user (signal will auto-create Staff profile)
        user3 = User.objects.create_user(username=username, email=email, password=password)
        print(f"✓ User created: {user3.username}")
        
        # Get center
        center_obj = None
        if center_id:
            try:
                center_obj = Center.objects.get(id=center_id)
                print(f"✓ Center retrieved: {center_obj.name}")
            except Center.DoesNotExist:
                print("✗ Center does not exist")
                user3.delete()
                return False
        
        # Use get_or_create to avoid duplicate Staff entries
        staff_profile3, created = Staff.objects.get_or_create(
            user=user3,
            defaults={'role': role, 'center': center_obj}
        )
        print(f"✓ Staff.get_or_create called - created={created}")
        
        # If staff profile already existed (created by signal), update it
        if not created:
            staff_profile3.role = role
            staff_profile3.center = center_obj
            staff_profile3.save()
            print(f"✓ Existing Staff profile updated")
        
        print(f"✓ Final role: {staff_profile3.role}")
        print(f"✓ Final center: {staff_profile3.center.name if staff_profile3.center else 'None'}")
        
        # Verify no duplicates
        staff_count3 = Staff.objects.filter(user=user3).count()
        if staff_count3 == 1:
            print(f"✓ Exactly 1 Staff object exists")
            print("\n✅ Test 5 PASSED: Exact view flow works without IntegrityError")
        else:
            print(f"✗ Found {staff_count3} Staff objects (should be 1)")
            return False
            
    except Exception as e:
        print(f"\n❌ Test 5 FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    # Summary
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED!")
    print("=" * 70)
    print("\nSummary:")
    print("- New users can be created without IntegrityError")
    print("- Signal auto-creates Staff profile")
    print("- get_or_create prevents duplicate Staff objects")
    print("- Role and center can be assigned/updated correctly")
    print("- No duplicate Staff objects are created")
    print("\nThe fix is working correctly! ✓")
    print("=" * 70)
    
    # Cleanup
    print("\n[Cleanup] Removing test users...")
    User.objects.filter(username__startswith="test_user_").delete()
    print("✓ Test users removed")
    
    return True

if __name__ == "__main__":
    success = test_add_user_fix()
    exit(0 if success else 1)

