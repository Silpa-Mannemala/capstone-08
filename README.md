# NetPulse Django Backend

An independent Django backend for the NetPulse network-monitoring scenario. It uses Django's default SQLite database and the built-in Django Admin. It does not connect to another NetPulse application or database.

## Setup

From the workspace root, check Python and create the virtual environment:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, allow scripts for the current terminal with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again. On Linux or macOS, activate with `source .venv/bin/activate` instead.

## Database and migrations

The project uses the independent default SQLite database at `db.sqlite3` in the workspace root. Apply migrations with:

```powershell
python manage.py makemigrations
python manage.py migrate
```

Inspect migration status with `python manage.py showmigrations devices`. To verify that model changes have no ungenerated migrations, run `python manage.py makemigrations --check --dry-run`.

## Django ORM

The `devices.Device` model stores a unique device ID, name, device type, IP address, online/offline status, location, and creation timestamp. For example, in `python manage.py shell`:

```python
from devices.models import Device

Device.objects.all()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.get(device_id="RTR-001")
```

## Admin

Create an administrator interactively; Django will prompt for a username, email address, and password. Do not put credentials in source files or command history:

```powershell
python manage.py createsuperuser
```

Start the development server and open `/admin/` in your browser:

```powershell
python manage.py runserver
```

If port 8000 or 8001 is unavailable, use the verified local development port 8085:

```powershell
python manage.py runserver 8085
```

The admin supports creating, viewing, editing, and deleting devices. Its list page displays device ID, name, type, IP address, status, and location, with search by ID/name/IP and filters by type/status.

## Checks and tests

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test devices
```

## Server-rendered frontend

The Django template frontend provides:

- `/` for the live device and location summary.
- `/devices/` for the searchable, filterable device inventory.
- `/admin/` for Django Admin, including device creation and editing.

The inventory uses GET parameters for search (`q`), type (`device_type`), and status. Search checks device name, ID, IP address, and location. Filtering only reads records; changes are made through Django Admin. The frontend is rendered with Django views and templates and uses plain CSS.

The request follows Django's MTV flow: browser request -> URL pattern -> view -> model/ORM -> SQLite -> template -> browser response. The URL resolver selects a view, the view queries the `Device` model through the ORM, Django reads the independent SQLite database, and the template renders the response HTML.

Run the app on the verified local development port with:

```powershell
python manage.py runserver 8085
```

Then visit `http://127.0.0.1:8085/`, `http://127.0.0.1:8085/devices/`, or `http://127.0.0.1:8085/admin/`.

## Seed data and final verification

Run the idempotent seed command from the workspace root:

```powershell
python manage.py seed_devices
```

The command defines 15 devices: five routers, five switches, and five servers across Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai. The fresh-database result is 11 Online, 4 Offline, 5 locations, and 15 total devices. It uses `get_or_create` by device ID and never updates or deletes existing records. Its `Created` and `Existing` counts refer to these 15 predefined IDs; `Current total` includes all records already in the database. If a predefined ID already belongs to a learner record, that record is left unchanged.

For a quick ORM walkthrough, open `python manage.py shell` and try:

```python
from devices.models import Device

Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="server")
```

The ORM builds SQL from these QuerySets: `all()` corresponds to selecting rows, `count()` issues a count query, and `filter()` adds `WHERE` conditions. QuerySets are evaluated when results are needed; Django handles SQL values as parameters.

The dashboard and inventory continue to follow MTV: browser -> URL -> view -> model/ORM -> SQLite -> template -> browser. Dashboard counts and inventory searches/filters are read-only; use Django Admin to create or edit records.

### Screenshot checklist

- Dashboard at `/`: verify total, online, offline, and location metrics reflect the current database.
- Inventory at `/devices/`: capture the table with all seven requested columns and try a search by name, ID, IP, and location.
- Inventory filters: apply each device type and status, then use Clear; check that selected GET filters persist until cleared.
- Admin at `/admin/devices/device/`: after logging in, capture search and type/status filters.
- Add Device: verify the dashboard/inventory link opens the Django Admin add form (or login page with the add form as its destination).

Run the final checks in the active virtual environment:

```powershell
python manage.py check
python manage.py test
```