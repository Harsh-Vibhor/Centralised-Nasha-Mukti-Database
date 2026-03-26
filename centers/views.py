from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Staff, Center, Appointment
from .decorators import admin_required, staff_required, user_required, admin_or_staff_required
from django.utils import timezone
from datetime import datetime, timedelta

def home(request):
    return render(request, 'centers/home.html')

def role_selection(request):
    """Role selection page"""
    return render(request, 'centers/role_selection.html')

def admin_login(request):
    """Admin login page"""
    if request.user.is_authenticated:
        # Redirect to appropriate dashboard based on user's role
        return redirect_dashboard(request.user)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Check if user has admin role
            try:
                staff_profile = user.staff_profile
                if staff_profile.role == 'ADMIN':
                    login(request, user)
                    return redirect('admin_dashboard')
                else:
                    return render(request, 'centers/admin_login.html', {
                        'error': 'Invalid role selection for this user.'
                    })
            except Staff.DoesNotExist:
                return render(request, 'centers/admin_login.html', {
                    'error': 'Invalid role selection for this user.'
                })
        else:
            return render(request, 'centers/admin_login.html', {
                'error': 'Invalid username or password.'
            })
    
    return render(request, 'centers/admin_login.html')

def staff_login(request):
    """Center Staff login page"""
    if request.user.is_authenticated:
        return redirect_dashboard(request.user)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            try:
                staff_profile = user.staff_profile
                if staff_profile.role == 'CENTER_STAFF':
                    login(request, user)
                    return redirect('staff_dashboard')
                else:
                    return render(request, 'centers/staff_login.html', {
                        'error': 'Invalid role selection for this user.'
                    })
            except Staff.DoesNotExist:
                return render(request, 'centers/staff_login.html', {
                    'error': 'Invalid role selection for this user.'
                })
        else:
            return render(request, 'centers/staff_login.html', {
                'error': 'Invalid username or password.'
            })
    
    return render(request, 'centers/staff_login.html')

def user_login(request):
    """User login page"""
    if request.user.is_authenticated:
        return redirect_dashboard(request.user)

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            try:
                staff_profile = user.staff_profile
                if staff_profile.role == 'USER':
                    login(request, user)
                    return redirect('user_dashboard')
                else:
                    return render(request, 'centers/user_login.html', {
                        'error': 'Invalid role selection for this user.'
                    })
            except Staff.DoesNotExist:
                return render(request, 'centers/user_login.html', {
                    'error': 'Invalid role selection for this user.'
                })
        else:
            return render(request, 'centers/user_login.html', {
                'error': 'Invalid username or password.'
            })

    return render(request, 'centers/user_login.html')

def redirect_dashboard(user):
    """Helper function to redirect user to appropriate dashboard"""
    try:
        staff_profile = user.staff_profile
        if staff_profile.role == 'ADMIN':
            return redirect('admin_dashboard')
        elif staff_profile.role == 'CENTER_STAFF':
            return redirect('staff_dashboard')
        elif staff_profile.role == 'USER':
            return redirect('user_dashboard')
    except Staff.DoesNotExist:
        pass
    return redirect('home')

def logout_view(request):
    """Logout view"""
    logout(request)
    messages.success(request, "You've been logged out successfully.")
    return redirect('home')

def get_dashboard_url(user):
    """Helper function to get dashboard URL based on user role"""
    try:
        staff_profile = user.staff_profile
        if staff_profile.role == 'ADMIN':
            return 'admin_dashboard'
        elif staff_profile.role == 'CENTER_STAFF':
            return 'staff_dashboard'
        elif staff_profile.role == 'USER':
            return 'user_dashboard'
    except Staff.DoesNotExist:
        pass
    return 'home'

@admin_required
def admin_dashboard(request):
    """Admin dashboard with statistics and management features"""
    from django.contrib.auth.models import User
    from django.db.models import Count
    import json

    staff_profile = request.user.staff_profile

    # Get statistics for admin
    total_centers = Center.objects.count()
    total_users = User.objects.count()
    total_staff = Staff.objects.filter(role='CENTER_STAFF').count()
    total_appointments = Appointment.objects.count()

    # Get appointment statistics by status
    pending_appointments = Appointment.objects.filter(status='PENDING').count()
    approved_appointments = Appointment.objects.filter(status='APPROVED').count()
    completed_appointments = Appointment.objects.filter(status='COMPLETED').count()
    cancelled_appointments = Appointment.objects.filter(status='CANCELLED').count()

    # Get appointments per center for bar chart
    appointments_per_center = Center.objects.annotate(
        appointment_count=Count('appointments')
    ).values('name', 'appointment_count').order_by('-appointment_count')

    # Prepare data for charts
    center_names = [center['name'] for center in appointments_per_center]
    center_counts = [center['appointment_count'] for center in appointments_per_center]

    return render(request, 'centers/admin_dashboard.html', {
        'user': request.user,
        'staff_profile': staff_profile,
        'total_centers': total_centers,
        'total_users': total_users,
        'total_staff': total_staff,
        'total_appointments': total_appointments,
        'pending_appointments': pending_appointments,
        'approved_appointments': approved_appointments,
        'completed_appointments': completed_appointments,
        'cancelled_appointments': cancelled_appointments,
        # Chart data
        'center_names_json': json.dumps(center_names),
        'center_counts_json': json.dumps(center_counts),
    })

@staff_required
def staff_dashboard(request):
    """Center Staff dashboard with their center's statistics"""
    from django.contrib.auth.models import User
    staff_profile = request.user.staff_profile

    # Get statistics for staff's assigned center
    center = staff_profile.center
    total_users = 0
    total_appointments = 0
    pending_appointments = 0
    approved_appointments = 0
    completed_appointments = 0
    cancelled_appointments = 0

    if center:
        # Get appointments for this center
        center_appointments = Appointment.objects.filter(center=center)
        total_appointments = center_appointments.count()
        pending_appointments = center_appointments.filter(status='PENDING').count()
        approved_appointments = center_appointments.filter(status='APPROVED').count()
        completed_appointments = center_appointments.filter(status='COMPLETED').count()
        cancelled_appointments = center_appointments.filter(status='CANCELLED').count()

        # Get users who have appointments at this center
        total_users = User.objects.filter(appointments__center=center).distinct().count()

    return render(request, 'centers/staff_dashboard.html', {
        'user': request.user,
        'staff_profile': staff_profile,
        'center': center,
        'total_users': total_users,
        'total_appointments': total_appointments,
        'pending_appointments': pending_appointments,
        'approved_appointments': approved_appointments,
        'completed_appointments': completed_appointments,
        'cancelled_appointments': cancelled_appointments,
    })

@user_required
def user_dashboard(request):
    """User dashboard with profile and assigned center information"""
    staff_profile = request.user.staff_profile

    # Get user's center based on role:
    # - For CENTER_STAFF: Show their assigned center from staff profile
    # - For USER: Show center from their latest active appointment
    # - For ADMIN: Show their assigned center (if any)
    center = None

    if staff_profile.role == 'CENTER_STAFF':
        center = staff_profile.center
    elif staff_profile.role == 'USER':
        # Get the latest active appointment (PENDING or APPROVED)
        latest_appointment = Appointment.objects.filter(
            user=request.user,
            status__in=['PENDING', 'APPROVED']
        ).select_related('center').order_by('-appointment_date').first()

        if latest_appointment:
            center = latest_appointment.center
    else:  # ADMIN
        center = staff_profile.center

    # Get total number of centers available
    total_centers = Center.objects.count()

    return render(request, 'centers/user_dashboard.html', {
        'user': request.user,
        'staff_profile': staff_profile,
        'center': center,
        'total_centers': total_centers,
    })

# ==================== Centers Module Views ====================

@login_required
def centers_list(request):
    """List all centers - accessible to all logged-in users with different permissions"""
    centers = Center.objects.all()

    # Check user permissions
    can_manage = can_manage_centers(request.user) if request.user.is_authenticated else False

    return render(request, 'centers/centers_list.html', {
        'centers': centers,
        'can_manage': can_manage
    })

@admin_required
def add_center(request):
    """Add new center - Admin only"""
    if request.method == 'POST':
        name = request.POST.get('name')
        address = request.POST.get('address')
        state = request.POST.get('state')
        contact_number = request.POST.get('contact_number')
        capacity = request.POST.get('capacity')
        
        if not capacity:
            capacity = 0
        else:
            try:
                capacity = int(capacity)
            except ValueError:
                capacity = 0
        
        center = Center.objects.create(
            name=name,
            address=address,
            state=state,
            contact_number=contact_number,
            capacity=capacity
        )
        messages.success(request, 'Center added successfully!')
        return redirect('centers_list')
    
    return render(request, 'centers/add_center.html', {
        'states': Center.INDIAN_STATES
    })

@admin_required
def edit_center(request, id):
    """Edit center - Admin only"""
    center = get_object_or_404(Center, id=id)
    
    if request.method == 'POST':
        center.name = request.POST.get('name')
        center.address = request.POST.get('address')
        center.state = request.POST.get('state')
        center.contact_number = request.POST.get('contact_number')
        capacity = request.POST.get('capacity')
        
        if not capacity:
            center.capacity = 0
        else:
            try:
                center.capacity = int(capacity)
            except ValueError:
                center.capacity = 0
        
        center.save()
        messages.success(request, 'Center updated successfully!')
        return redirect('centers_list')
    
    return render(request, 'centers/edit_center.html', {
        'center': center,
        'states': Center.INDIAN_STATES
    })

@admin_required
def delete_center(request, id):
    """Delete center - Admin only"""
    center = get_object_or_404(Center, id=id)
    
    if request.method == 'POST':
        center.delete()
        messages.success(request, 'Center deleted successfully!')
        return redirect('centers_list')
    
    return render(request, 'centers/delete_center.html', {
        'center': center
    })

def can_manage_centers(user):
    """Helper function to check if user can add/edit/delete centers"""
    try:
        staff_profile = user.staff_profile
        return staff_profile.role == 'ADMIN'
    except Staff.DoesNotExist:
        return False

# ==================== Staff Management Views (Admin Only) ====================

@admin_required
def manage_staff(request):
    """Admin view to manage staff members (CENTER_STAFF role only) and their center assignments"""
    # Only show users with CENTER_STAFF role
    staff_members = Staff.objects.select_related('user', 'center').filter(role='CENTER_STAFF')

    return render(request, 'centers/manage_staff.html', {
        'staff_members': staff_members
    })

@admin_required
def assign_staff_center(request, staff_id):
    """Admin view to assign or change a staff member's center"""
    staff_member = get_object_or_404(Staff, id=staff_id)
    centers = Center.objects.all()

    if request.method == 'POST':
        center_id = request.POST.get('center_id')

        if center_id:
            center = get_object_or_404(Center, id=center_id)
            staff_member.center = center
            staff_member.save()
            messages.success(request, f'Successfully assigned {staff_member.user.username} to {center.name}')
        else:
            # Unassign center
            staff_member.center = None
            staff_member.save()
            messages.success(request, f'Successfully unassigned {staff_member.user.username} from center')

        return redirect('manage_staff')

    return render(request, 'centers/assign_staff_center.html', {
        'staff_member': staff_member,
        'centers': centers
    })

# ==================== User Management Views ====================

@admin_required
def manage_users(request):
    """Admin view to manage all users with their appointments"""
    from django.contrib.auth.models import User
    from django.db.models import Count

    # Get all users with their appointment counts
    users = User.objects.annotate(
        appointment_count=Count('appointments')
    ).select_related('staff_profile').prefetch_related('appointments')

    # Get user details with center assignments
    user_data = []
    for user in users:
        try:
            staff_profile = user.staff_profile
            role = staff_profile.get_role_display()

            # For Staff, show their assigned center from staff profile
            # For Users, show center from their latest appointment
            if staff_profile.role == 'CENTER_STAFF':
                assigned_center = staff_profile.center.name if staff_profile.center else "Not Assigned"
            else:
                # Get the latest appointment's center
                latest_appointment = user.appointments.order_by('-created_at').first()
                if latest_appointment:
                    assigned_center = latest_appointment.center.name
                else:
                    assigned_center = "No center chosen yet"
        except Staff.DoesNotExist:
            assigned_center = "No center chosen yet"
            role = "No Role"

        user_data.append({
            'user': user,
            'role': role,
            'assigned_center': assigned_center,
            'total_appointments': user.appointment_count
        })

    return render(request, 'centers/manage_users.html', {
        'user_data': user_data
    })

@admin_required
def add_user(request):
    """Admin view to add a new user"""
    from django.contrib.auth.models import User

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role')
        center_id = request.POST.get('center_id')

        if username and password and role:
            # Check if username already exists
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
            else:
                try:
                    # Create user (signal will auto-create Staff profile)
                    user = User.objects.create_user(username=username, email=email, password=password)

                    # Get or create staff profile (in case signal didn't fire or profile exists)
                    center = None
                    if center_id:
                        try:
                            center = Center.objects.get(id=center_id)
                        except Center.DoesNotExist:
                            messages.error(request, 'Selected center does not exist.')
                            user.delete()  # Rollback user creation
                            return render(request, 'centers/add_user.html', {'centers': Center.objects.all()})

                    # Use get_or_create to avoid duplicate Staff entries
                    staff_profile, created = Staff.objects.get_or_create(
                        user=user,
                        defaults={'role': role, 'center': center}
                    )

                    # If staff profile already existed (created by signal), update it
                    if not created:
                        staff_profile.role = role
                        staff_profile.center = center
                        staff_profile.save()

                    messages.success(request, f'User {username} created successfully with {staff_profile.get_role_display()} role!')
                    return redirect('manage_users')

                except Exception as e:
                    messages.error(request, f'Error creating user: {str(e)}')
        else:
            messages.error(request, 'Please fill in all required fields.')

    centers = Center.objects.all()
    return render(request, 'centers/add_user.html', {
        'centers': centers
    })

@admin_required
def edit_user(request, user_id):
    """Admin view to edit a user"""
    from django.contrib.auth.models import User

    user = get_object_or_404(User, id=user_id)

    try:
        staff_profile = user.staff_profile
    except Staff.DoesNotExist:
        # Create staff profile if it doesn't exist
        staff_profile = Staff.objects.create(user=user, role='USER')

    if request.method == 'POST':
        email = request.POST.get('email')
        role = request.POST.get('role')
        center_id = request.POST.get('center_id')

        # Update user
        user.email = email
        user.save()

        # Update staff profile
        staff_profile.role = role

        # For USER role, ignore center assignment (users choose via appointments)
        # For CENTER_STAFF, center is required
        # For ADMIN, center is optional
        if role == 'USER':
            staff_profile.center = None
        elif center_id:
            staff_profile.center = Center.objects.get(id=center_id)
        else:
            staff_profile.center = None

        staff_profile.save()

        messages.success(request, f'User {user.username} updated successfully!')
        return redirect('manage_users')

    centers = Center.objects.all()
    return render(request, 'centers/edit_user.html', {
        'edited_user': user,
        'staff_profile': staff_profile,
        'centers': centers
    })

@admin_required
def delete_user(request, user_id):
    """Admin view to delete a user"""
    from django.contrib.auth.models import User

    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} deleted successfully!')
        return redirect('manage_users')

    return render(request, 'centers/delete_user.html', {
        'deleted_user': user
    })

@login_required
def view_users(request):
    """Staff view to view users (read-only)"""
    from django.contrib.auth.models import User
    from django.db.models import Count

    try:
        staff_profile = request.user.staff_profile

        if staff_profile.role == 'CENTER_STAFF':
            # Staff can only see users who have appointments at their center
            if staff_profile.center:
                users = User.objects.filter(
                    appointments__center=staff_profile.center
                ).annotate(
                    appointment_count=Count('appointments')
                ).distinct().select_related('staff_profile')
            else:
                users = User.objects.none()
        else:
            return HttpResponseForbidden("You don't have permission to view users.")

        # Get user details
        user_data = []
        for user in users:
            try:
                user_staff_profile = user.staff_profile
                role = user_staff_profile.get_role_display()

                # For Staff, show their assigned center from staff profile
                # For Users, show center from their latest appointment
                if user_staff_profile.role == 'CENTER_STAFF':
                    assigned_center = user_staff_profile.center.name if user_staff_profile.center else "Not Assigned"
                else:
                    # Get the latest appointment's center
                    latest_appointment = user.appointments.order_by('-created_at').first()
                    if latest_appointment:
                        assigned_center = latest_appointment.center.name
                    else:
                        assigned_center = "No center chosen yet"
            except Staff.DoesNotExist:
                assigned_center = "No center chosen yet"
                role = "No Role"

            user_data.append({
                'user': user,
                'role': role,
                'assigned_center': assigned_center,
                'total_appointments': user.appointment_count
            })

        return render(request, 'centers/view_users.html', {
            'user_data': user_data,
            'center': staff_profile.center
        })
    except Staff.DoesNotExist:
        return HttpResponseForbidden("You don't have permission to view users.")

# ==================== Appointment Views ====================

@login_required
def make_appointment(request):
    """User view to create a new appointment"""
    centers = Center.objects.all()

    if request.method == 'POST':
        center_id = request.POST.get('center_id')
        appointment_date = request.POST.get('appointment_date')
        appointment_time = request.POST.get('appointment_time')
        notes = request.POST.get('notes', '')

        if center_id and appointment_date and appointment_time:
            center = get_object_or_404(Center, id=center_id)

            # Combine date and time
            appointment_datetime_str = f"{appointment_date} {appointment_time}"
            appointment_datetime = datetime.strptime(appointment_datetime_str, '%Y-%m-%d %H:%M')

            # Check if appointment is in the future
            if appointment_datetime < datetime.now():
                messages.error(request, 'Appointment date and time must be in the future.')
            else:
                # Create appointment
                Appointment.objects.create(
                    user=request.user,
                    center=center,
                    appointment_date=appointment_datetime,
                    notes=notes,
                    status='PENDING'
                )
                messages.success(request, 'Appointment created successfully! Waiting for approval.')
                return redirect('user_information')
        else:
            messages.error(request, 'Please fill in all required fields.')

    return render(request, 'centers/make_appointment.html', {
        'centers': centers
    })

@login_required
def user_information(request):
    """User information page showing profile and appointments"""
    staff_profile = request.user.staff_profile

    # Get user's appointments
    upcoming_appointments = Appointment.objects.filter(
        user=request.user,
        appointment_date__gte=timezone.now(),
        status__in=['PENDING', 'APPROVED']
    ).select_related('center').order_by('appointment_date')

    past_appointments = Appointment.objects.filter(
        user=request.user,
        status='COMPLETED'
    ).select_related('center').order_by('-appointment_date')

    cancelled_appointments = Appointment.objects.filter(
        user=request.user,
        status='CANCELLED'
    ).select_related('center').order_by('-appointment_date')[:5]

    total_completed = past_appointments.count()

    return render(request, 'centers/user_information.html', {
        'staff_profile': staff_profile,
        'upcoming_appointments': upcoming_appointments,
        'past_appointments': past_appointments[:5],
        'cancelled_appointments': cancelled_appointments,
        'total_completed': total_completed
    })

@login_required
def cancel_appointment(request, appointment_id):
    """Cancel an appointment"""
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Check if user owns this appointment
    if appointment.user != request.user:
        return HttpResponseForbidden("You don't have permission to cancel this appointment.")

    # Check if appointment can be cancelled
    if appointment.status in ['COMPLETED', 'CANCELLED']:
        messages.error(request, 'This appointment cannot be cancelled.')
        return redirect('user_information')

    if request.method == 'POST':
        appointment.status = 'CANCELLED'
        appointment.save()
        messages.success(request, 'Appointment cancelled successfully.')
        return redirect('user_information')

    return render(request, 'centers/cancel_appointment.html', {
        'appointment': appointment
    })

@login_required
def appointments_list(request):
    """View all appointments - Admin sees all, Staff sees their center's, User sees their own"""
    try:
        staff_profile = request.user.staff_profile

        if staff_profile.role == 'ADMIN':
            appointments = Appointment.objects.select_related('user', 'center').all()
        elif staff_profile.role == 'CENTER_STAFF':
            if staff_profile.center:
                appointments = Appointment.objects.filter(
                    center=staff_profile.center
                ).select_related('user', 'center')
            else:
                appointments = Appointment.objects.none()
        else:  # USER
            appointments = Appointment.objects.filter(
                user=request.user
            ).select_related('center')

        # Filter by status if provided
        status_filter = request.GET.get('status')
        if status_filter:
            appointments = appointments.filter(status=status_filter)

        can_manage = staff_profile.role in ['ADMIN', 'CENTER_STAFF']

        return render(request, 'centers/appointments_list.html', {
            'appointments': appointments,
            'can_manage': can_manage,
            'staff_profile': staff_profile
        })
    except Staff.DoesNotExist:
        return HttpResponseForbidden("You don't have permission to view appointments.")

@admin_or_staff_required
def approve_appointment(request, appointment_id):
    """Admin/Staff approve an appointment"""
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Check if staff can manage this appointment
    try:
        staff_profile = request.user.staff_profile
        if staff_profile.role == 'CENTER_STAFF' and appointment.center != staff_profile.center:
            return HttpResponseForbidden("You can only approve appointments for your assigned center.")
    except Staff.DoesNotExist:
        return HttpResponseForbidden("You don't have permission to approve appointments.")

    appointment.status = 'APPROVED'
    appointment.save()
    messages.success(request, f'Appointment for {appointment.user.username} has been approved.')
    return redirect('appointments_list')

@admin_or_staff_required
def complete_appointment(request, appointment_id):
    """Admin/Staff mark an appointment as completed"""
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Check if staff can manage this appointment
    try:
        staff_profile = request.user.staff_profile
        if staff_profile.role == 'CENTER_STAFF' and appointment.center != staff_profile.center:
            return HttpResponseForbidden("You can only complete appointments for your assigned center.")
    except Staff.DoesNotExist:
        return HttpResponseForbidden("You don't have permission to complete appointments.")

    appointment.status = 'COMPLETED'
    appointment.save()
    messages.success(request, f'Appointment for {appointment.user.username} has been marked as completed.')
    return redirect('appointments_list')

@admin_or_staff_required
def admin_cancel_appointment(request, appointment_id):
    """Admin/Staff cancel an appointment"""
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Check if staff can manage this appointment
    try:
        staff_profile = request.user.staff_profile
        if staff_profile.role == 'CENTER_STAFF' and appointment.center != staff_profile.center:
            return HttpResponseForbidden("You can only cancel appointments for your assigned center.")
    except Staff.DoesNotExist:
        return HttpResponseForbidden("You don't have permission to cancel appointments.")

    # Check if appointment can be cancelled
    if appointment.status in ['COMPLETED', 'CANCELLED']:
        messages.error(request, 'This appointment cannot be cancelled.')
        return redirect('appointments_list')

    appointment.status = 'CANCELLED'
    appointment.save()
    messages.success(request, f'Appointment for {appointment.user.username} has been cancelled.')
    return redirect('appointments_list')
