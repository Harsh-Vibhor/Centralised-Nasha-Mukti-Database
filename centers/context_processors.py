from .models import Staff

def dashboard_url(request):
    """Context processor to provide dashboard URL based on user role"""
    dashboard_url_name = None
    user_role = None

    if request.user.is_authenticated:
        try:
            staff_profile = request.user.staff_profile
            user_role = staff_profile.role

            if staff_profile.role == 'ADMIN':
                dashboard_url_name = 'admin_dashboard'
            elif staff_profile.role == 'CENTER_STAFF':
                dashboard_url_name = 'staff_dashboard'
            elif staff_profile.role == 'USER':
                dashboard_url_name = 'user_dashboard'
        except Staff.DoesNotExist:
            pass

    return {
        'dashboard_url_name': dashboard_url_name,
        'user_role': user_role,
    }
