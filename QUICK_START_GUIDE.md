# Quick Start Guide - New Features

## 🚀 Getting Started

The Django development server is running at: **http://127.0.0.1:8000/**

---

## 📋 Test Credentials

Use these credentials to test different roles:

| Username | Password | Role | Purpose |
|----------|----------|------|---------|
| `admin` | `harsh123` | Admin | Test staff management and all appointments |
| `staff` | `harsh123` | Center Staff | Test center-specific appointment management |
| `user01` | `harsh123` | User | Test appointment booking and user information |

---

## 🎯 Feature 1: Staff Management (Admin Only)

### How to Access
1. Login as **admin**
2. You'll be redirected to **Admin Dashboard**
3. Click on **"Manage Staff"** card

### What You Can Do
- ✅ View all staff members in a table
- ✅ See their roles, assigned centers, and contact info
- ✅ Click **"Assign Center"** or **"Change Center"** to assign/reassign centers
- ✅ Unassign centers by selecting "-- Unassign Center --"

### Step-by-Step: Assign a Center to Staff
1. Navigate to: http://127.0.0.1:8000/manage-staff/
2. Find a staff member (e.g., "staff")
3. Click **"Assign Center"** button
4. Select a center from the dropdown (e.g., "Center 1 - Punjab")
5. Click **"Assign Center"** or **"Update Assignment"**
6. Staff member is now assigned to that center!

### Why This Matters
- **Center Staff** can only manage beneficiaries and appointments for their assigned center
- **Admin** can manage everything regardless of assignment
- **User** role assignment is optional (for organizational purposes)

---

## 🎯 Feature 2: Appointments System

### A. User: Making Appointments

#### How to Access
1. Login as **user01**
2. You'll be redirected to **User Dashboard**
3. Click on **"Make Appointment"** card (green button)

#### Step-by-Step: Create an Appointment
1. Navigate to: http://127.0.0.1:8000/appointments/make/
2. Select a center from the dropdown
   - Center information will appear automatically
3. Choose an appointment date (must be in the future)
4. Select a time (suggested: 9 AM - 5 PM)
5. Add optional notes (e.g., "First consultation")
6. Click **"Schedule Appointment"**
7. Your appointment is created with **PENDING** status!

#### View Your Appointments
1. From User Dashboard, click **"My Information"**
2. Navigate to: http://127.0.0.1:8000/user/information/
3. You'll see:
   - 📊 Your profile information
   - 📈 Statistics (upcoming and completed appointments)
   - 📅 Upcoming appointments with details
   - 📜 Past completed appointments
   - ❌ Recently cancelled appointments

#### Cancel an Appointment
1. In "My Information" page, find an upcoming appointment
2. Click **"Cancel Appointment"** button
3. Confirm the cancellation
4. Status changes to **CANCELLED**

---

### B. Staff: Managing Appointments

#### How to Access
1. Login as **staff**
2. You'll be redirected to **Staff Dashboard**
3. Click on **"Appointments"** card

#### What You Can Do
- ✅ View appointments for **your assigned center only**
- ✅ Approve pending appointments
- ✅ Mark approved appointments as completed
- ✅ Filter appointments by status

#### Step-by-Step: Approve an Appointment
1. Navigate to: http://127.0.0.1:8000/appointments/
2. Find a **PENDING** appointment (yellow badge)
3. Click **"Approve"** button
4. Status changes to **APPROVED** (green badge)
5. User is notified!

#### Step-by-Step: Complete an Appointment
1. Find an **APPROVED** appointment (green badge)
2. Click **"Complete"** button
3. Status changes to **COMPLETED** (blue badge)
4. Appointment is marked as attended!

#### Important Notes for Staff
- ⚠️ You can **only** manage appointments for your assigned center
- ⚠️ You must be assigned to a center first (ask admin)
- ⚠️ Attempting to manage other centers' appointments will be blocked

---

### C. Admin: Managing All Appointments

#### How to Access
1. Login as **admin**
2. You'll be redirected to **Admin Dashboard**
3. Click on **"Appointments"** card

#### What You Can Do
- ✅ View **ALL** appointments from all centers
- ✅ Approve any pending appointment
- ✅ Complete any approved appointment
- ✅ Filter by status (Pending, Approved, Completed, Cancelled)

#### Step-by-Step: Filter Appointments
1. Navigate to: http://127.0.0.1:8000/appointments/
2. Use the **"Filter by Status"** dropdown
3. Select a status (e.g., "Pending")
4. Click **"Filter"**
5. See only appointments with that status
6. Click **"Clear"** to see all appointments again

---

## 🎨 Visual Guide: Appointment Status Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    APPOINTMENT LIFECYCLE                     │
└─────────────────────────────────────────────────────────────┘

1. USER CREATES APPOINTMENT
   └─> Status: PENDING (Yellow Badge)
       │
       │ Staff/Admin clicks "Approve"
       ▼
2. APPOINTMENT APPROVED
   └─> Status: APPROVED (Green Badge)
       │
       │ Staff/Admin clicks "Complete"
       ▼
3. APPOINTMENT COMPLETED
   └─> Status: COMPLETED (Blue Badge)
       │
       └─> Counted in "Total Completed"

ALTERNATIVE PATH:
   PENDING or APPROVED
       │
       │ User clicks "Cancel"
       ▼
   Status: CANCELLED (Red Badge)
```

---

## 🔗 Quick Links

### Admin URLs
- Admin Dashboard: http://127.0.0.1:8000/admin_dashboard/
- Manage Staff: http://127.0.0.1:8000/manage-staff/
- All Appointments: http://127.0.0.1:8000/appointments/

### Staff URLs
- Staff Dashboard: http://127.0.0.1:8000/staff_dashboard/
- Center Appointments: http://127.0.0.1:8000/appointments/

### User URLs
- User Dashboard: http://127.0.0.1:8000/user_dashboard/
- Make Appointment: http://127.0.0.1:8000/appointments/make/
- My Information: http://127.0.0.1:8000/user/information/

### General URLs
- Home: http://127.0.0.1:8000/
- Login: http://127.0.0.1:8000/login/
- Centers Directory: http://127.0.0.1:8000/centers/

---

## 🧪 Testing Scenarios

### Scenario 1: Complete User Journey
1. Login as **user01**
2. Create an appointment at "Center 1"
3. View it in "My Information" (should be PENDING)
4. Logout
5. Login as **admin**
6. Assign "staff" to "Center 1" via Manage Staff
7. Logout
8. Login as **staff**
9. View appointments (should see user01's appointment)
10. Approve the appointment
11. Complete the appointment
12. Logout
13. Login as **user01**
14. Check "My Information" (should show as COMPLETED)

### Scenario 2: Test Access Control
1. Login as **staff** (without center assignment)
2. Try to approve an appointment → Should see warning
3. Logout
4. Login as **admin**
5. Assign "staff" to "Center 1"
6. Logout
7. Login as **staff**
8. Try to approve appointment from "Center 2" → Should be blocked
9. Approve appointment from "Center 1" → Should work!

### Scenario 3: Test Cancellation
1. Login as **user01**
2. Create an appointment
3. Go to "My Information"
4. Click "Cancel Appointment"
5. Confirm cancellation
6. Appointment status changes to CANCELLED
7. Cannot cancel again (button disappears)

---

## 📊 Dashboard Features Summary

### Admin Dashboard
- 📈 System-wide statistics
- 🏥 Centers Management
- 👥 Beneficiaries Management
- 👨‍💼 **Staff Management** (NEW)
- 📅 **Appointments** (NEW)

### Staff Dashboard
- 📊 Center-specific statistics
- 👥 Beneficiaries for assigned center
- 🏥 Centers Directory
- 📅 **Appointments** (NEW)

### User Dashboard
- 👤 Profile information
- 🏥 Centers Directory
- 📅 **Make Appointment** (NEW)
- ℹ️ **My Information** (NEW)

---

## ❓ Troubleshooting

### "You don't have permission to view appointments"
- **Solution**: Make sure you're logged in with the correct role

### "You can only approve appointments for your assigned center"
- **Solution**: Ask admin to assign you to a center via Manage Staff

### "Appointment date and time must be in the future"
- **Solution**: Select a date and time that hasn't passed yet

### "No appointments found"
- **Solution**: Create some test appointments first, or clear filters

---

## 🎉 Success Indicators

You'll know everything is working when:
- ✅ Admin can see and use "Manage Staff" section
- ✅ Admin can assign centers to staff members
- ✅ Users can create appointments
- ✅ Users can view their appointments in "My Information"
- ✅ Staff can approve/complete appointments for their center
- ✅ Admin can manage all appointments
- ✅ Status badges show correct colors
- ✅ Cancelled appointments cannot be modified

---

## 📞 Support

If you encounter any issues:
1. Check the Django server console for errors
2. Verify you're using the correct role/credentials
3. Ensure staff members are assigned to centers (for staff role)
4. Review the access control matrix in NEW_FEATURES_SUMMARY.md

---

**Happy Testing! 🚀**

