from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.role_selection, name='login'),
    path('login/admin/', views.admin_login, name='admin_login'),
    path('login/staff/', views.staff_login, name='staff_login'),
    path('login/user/', views.user_login, name='user_login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('staff-dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),
    # Centers Module URLs
    path('centers/', views.centers_list, name='centers_list'),
    path('centers/add/', views.add_center, name='add_center'),
    path('centers/<int:id>/edit/', views.edit_center, name='edit_center'),
    path('centers/<int:id>/delete/', views.delete_center, name='delete_center'),
    # Staff Management URLs (Admin Only)
    path('manage-staff/', views.manage_staff, name='manage_staff'),
    path('manage-staff/<int:staff_id>/assign-center/', views.assign_staff_center, name='assign_staff_center'),
    # User Management URLs
    path('manage-users/', views.manage_users, name='manage_users'),
    path('manage-users/add/', views.add_user, name='add_user'),
    path('manage-users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('manage-users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('view-users/', views.view_users, name='view_users'),
    # Appointment URLs
    path('appointments/', views.appointments_list, name='appointments_list'),
    path('appointments/make/', views.make_appointment, name='make_appointment'),
    path('appointments/<int:appointment_id>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('appointments/<int:appointment_id>/approve/', views.approve_appointment, name='approve_appointment'),
    path('appointments/<int:appointment_id>/complete/', views.complete_appointment, name='complete_appointment'),
    path('appointments/<int:appointment_id>/admin-cancel/', views.admin_cancel_appointment, name='admin_cancel_appointment'),
    path('user/information/', views.user_information, name='user_information'),
]
