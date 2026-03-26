from functools import wraps
from django.shortcuts import redirect
from .models import Staff

def admin_required(view_func):
    """
    Decorator to ensure the user has ADMIN role.
    Redirects to login if not authenticated or doesn't have admin role.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        try:
            staff_profile = request.user.staff_profile
            if staff_profile.role != 'ADMIN':
                return redirect('login')
        except Staff.DoesNotExist:
            return redirect('login')
        
        return view_func(request, *args, **kwargs)
    
    return _wrapped_view

def staff_required(view_func):
    """
    Decorator to ensure the user has CENTER_STAFF role.
    Redirects to login if not authenticated or doesn't have staff role.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        try:
            staff_profile = request.user.staff_profile
            if staff_profile.role != 'CENTER_STAFF':
                return redirect('login')
        except Staff.DoesNotExist:
            return redirect('login')
        
        return view_func(request, *args, **kwargs)
    
    return _wrapped_view

def user_required(view_func):
    """
    Decorator to ensure the user has USER role.
    Redirects to login if not authenticated or doesn't have user role.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        try:
            staff_profile = request.user.staff_profile
            if staff_profile.role != 'USER':
                return redirect('login')
        except Staff.DoesNotExist:
            return redirect('login')

        return view_func(request, *args, **kwargs)

    return _wrapped_view

def admin_or_staff_required(view_func):
    """
    Decorator to ensure the user has ADMIN or CENTER_STAFF role.
    Redirects to login if not authenticated or doesn't have appropriate role.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        try:
            staff_profile = request.user.staff_profile
            if staff_profile.role not in ['ADMIN', 'CENTER_STAFF']:
                return redirect('login')
        except Staff.DoesNotExist:
            return redirect('login')

        return view_func(request, *args, **kwargs)

    return _wrapped_view
