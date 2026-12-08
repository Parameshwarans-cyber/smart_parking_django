# Smart Parking Management System (Django)

A starter full-stack Django project for a four-person team.

## Included modules

1. `vehicles` — customers, vehicle registration, check-in and check-out sessions
2. `parking` — parking slots and availability/allocation
3. `payments` — parking payment records and receipt view
4. `charging` — EV charging points, charging sessions and charging fee calculation

The project uses Django templates, SQLite, and a small custom CSS file. No external frontend framework is required.

## Requirements

- Python 3.10+
- pip

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python manage.py makemigrations vehicles parking payments charging
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/

Admin: http://127.0.0.1:8000/admin/

`seed_demo` creates sample parking slots and charging points. It is safe to run more than once.

## Demo business rules

- Parking fees are configurable in `vehicles/services.py`.
- Billing rounds any partial hour up to the next hour.
- First parking hour costs ₹30; each additional hour costs ₹20.
- EV charging costs ₹15 per kWh (demo rate).
- Charging kWh is entered by the operator when a charging session is completed.
- This starter records payment status; it does **not** connect to a real payment gateway.
- This starter does not connect to physical sensors or chargers.

## Team split

- Member 1: `vehicles/` — customer and vehicle entry
- Member 2: `parking/` — slots and allocation
- Member 3: `payments/` — checkout and payment records
- Member 4: `charging/` — charging points, sessions and dashboard

All members should agree before changing shared model fields. Use Git branches and merge frequently.

## Important production improvements

Before real deployment, set a secret key through environment variables, set `DEBUG=False`, configure allowed hosts, use PostgreSQL, add HTTPS, backups, audit logging, and integrate a verified payment provider. Review concurrency and permissions before handling real customer data.
