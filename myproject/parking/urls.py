from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(
        template_name="parking/login.html",
        redirect_authenticated_user=True
    ), name="login"),

    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("", views.dashboard, name="dashboard"),

    path("vehicles/", views.vehicle_list, name="vehicle_list"),
    path("vehicles/add/", views.vehicle_create, name="vehicle_create"),
    path("vehicle-exit/", views.vehicle_exit, name="vehicle_exit"),
    path("slots/", views.parking_slot_list, name="parking_slot_list"),
    path("slots/add/", views.parking_slot_create, name="parking_slot_create"),
    path("vehicle-entry/", views.vehicle_entry, name="vehicle_entry"),
    path("parking-fees/", views.parking_fee_management, name="parking_fee_management"),
    path("vehicle-search/", views.vehicle_search, name="vehicle_search"),
    path("parking-record/<int:record_id>/update/", views.parking_record_update, name="parking_record_update"),
    path("reports/", views.parking_reports, name="parking_reports"),
    path("database-backup/", views.database_backup, name="database_backup"),
    path("parking-records/", views.parking_record_list, name="parking_record_list"),
    
]