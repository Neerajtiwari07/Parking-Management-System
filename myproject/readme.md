# 🚗 Parking Management System

A web-based **Parking Management System** developed using Python Django, SQLite, HTML, CSS and Bootstrap 5. This application helps administrators manage vehicle registration, parking slots, vehicle entry and exit, parking fees, parking records and daily reports through a simple web interface.

## 📌 Project Overview

The Parking Management System is designed to automate daily parking operations. It provides a centralized platform where administrators can register vehicles, allocate parking slots, track vehicle entries and exits, calculate parking charges and maintain parking history.

All application data is stored in an SQLite database for permanent storage.

## ✨ Features

- Administrator Login and Logout
- Vehicle Registration
- Parking Slot Allocation
- Vehicle Entry Management
- Automatic Parking Token Generation
- Vehicle Exit Management
- Automatic Parking Fee Calculation
- Parking Payment Status Management
- Vehicle Search and Parking History
- Parking Slot Status Management
- Parking Record Update
- Daily Parking Reports
- SQLite Database Backup
- Responsive Admin Dashboard

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Django 6.1.4 | Web Framework |
| SQLite | Database |
| HTML5 | Page Structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive UI |
| Bootstrap Icons | Icons |
| Visual Studio Code | Development IDE |

## 📂 Project Structure

```text
ParkingManagementSystem/
│
├── venv/
│
└── myproject/
    │
    ├── manage.py
    ├── db.sqlite3
    │
    ├── myproject/
    │   ├── __init__.py
    │   ├── settings.py
    │   ├── urls.py
    │   ├── asgi.py
    │   └── wsgi.py
    │
    ├── parking/
    │   ├── migrations/
    │   ├── templates/
    │   │   └── parking/
    │   │       ├── login.html
    │   │       ├── dashboard.html
    │   │       ├── vehicle_form.html
    │   │       ├── vehicle_list.html
    │   │       ├── slot_form.html
    │   │       ├── slot_list.html
    │   │       ├── vehicle_entry.html
    │   │       ├── vehicle_exit.html
    │   │       ├── parking_fee.html
    │   │       ├── vehicle_search.html
    │   │       ├── parking_record_update.html
    │   │       ├── parking_records.html
    │   │       ├── parking_reports.html
    │   │       └── database_backup.html
    │   │
    │   ├── admin.py
    │   ├── apps.py
    │   ├── forms.py
    │   ├── models.py
    │   ├── urls.py
    │   └── views.py
    │
    └── database_backups/
```

## 📋 System Modules

The project contains the following 12 modules:

1. **Administrator Authentication** – Secure administrator login and logout.
2. **Vehicle Registration** – Register vehicle number, owner name, contact number and vehicle type.
3. **Parking Slot Allocation** – Allocate available parking slots according to vehicle type.
4. **Vehicle Entry Management** – Record vehicle entry time, parking slot and parking token.
5. **Vehicle Exit Management** – Record vehicle exit time and release the allocated parking slot.
6. **Parking Fee Management** – Calculate parking charges based on vehicle type and parking duration.
7. **Vehicle Search** – Search records using vehicle number, owner name, parking token or slot number.
8. **Parking Slot Status Management** – Monitor available, occupied and reserved parking slots.
9. **Parking Record Update** – Update owner details, vehicle information and allocated parking slot.
10. **Parking Reports** – View daily vehicle entries, exits, parking availability and fee collection.
11. **Database Backup Management** – Create separate copies of the SQLite database.
12. **Logout and System Exit** – Terminate the administrator session securely.

## 💰 Parking Fee Structure

The application uses the following sample hourly parking charges:

| Vehicle Type | Charge Per Hour |
|---|---:|
| Two Wheeler | ₹10 |
| Four Wheeler | ₹20 |
| Heavy Vehicle | ₹40 |

**Fee Calculation Rule:** A minimum of one hour is charged. Additional time is rounded up to the next complete hour.

These rates can be modified in the vehicle exit view.

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or above
- Visual Studio Code
- Web Browser (Google Chrome or Microsoft Edge)

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Or download and extract the project folder.

### Step 2: Open Project Folder

Open the project in Visual Studio Code.

### Step 3: Create Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Django

```bash
python -m pip install django==6.1.4
```

### Step 6: Navigate to Django Project Folder

```bash
cd myproject
```

### Step 7: Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 8: Create Administrator Account

```bash
python manage.py createsuperuser
```

Enter the username, email and password when prompted.

### Step 9: Run Development Server

```bash
python manage.py runserver
```

### Step 10: Open Application

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

Login using your administrator credentials.

## 🌐 Application URLs

| Page | URL |
|---|---|
| Admin Dashboard | `/` |
| Administrator Login | `/login/` |
| Vehicle Registration | `/vehicles/add/` |
| View Vehicles | `/vehicles/` |
| Add Parking Slot | `/slots/add/` |
| View Parking Slots | `/slots/` |
| Vehicle Entry | `/vehicle-entry/` |
| Vehicle Exit | `/vehicle-exit/` |
| Parking Fee Management | `/parking-fees/` |
| Vehicle Search | `/vehicle-search/` |
| Parking Records | `/parking-records/` |
| Parking Reports | `/reports/` |
| Database Backup | `/database-backup/` |
| Django Admin | `/admin/` |
| Logout | `/logout/` |

## 🗄️ Database Management

The application uses SQLite as its database.

Database file:

```text
db.sqlite3
```

The Database Backup Management module creates separate database copies in:

```text
database_backups/
```

This helps protect parking records against accidental data loss.

## 🔐 Authentication

The application uses Django's built-in authentication system.

- Administrator login is required to access the dashboard.
- Protected pages require authentication.
- Logout terminates the authenticated session.
- After logout, the administrator is redirected to the login page.

## 🧪 Testing

The following operations can be tested:

- Administrator Login and Logout
- Vehicle Registration
- Parking Slot Creation
- Vehicle Entry and Token Generation
- Vehicle Exit and Slot Availability
- Parking Fee Calculation
- Payment Status Update
- Vehicle Search
- Parking Record Update
- Daily Parking Reports
- Database Backup Creation

## 🎯 Project Objectives

- To develop a web-based parking management application using Django.
- To digitize vehicle parking operations.
- To manage parking slot availability efficiently.
- To maintain vehicle entry and exit records.
- To calculate parking charges automatically.
- To maintain parking history securely.
- To generate operational parking reports.
- To provide permanent database storage using SQLite.

## 🚀 Future Enhancements

- Online Payment Gateway Integration
- QR-Based Parking Tickets
- Automated Vehicle Entry System
- SMS Notifications
- Integration with larger database systems

 
