# NetPulse Verification Evidence

Captured from the existing project database and local app at `http://127.0.0.1:8085/` on 2026-12-03. The seed command uses `get_or_create`; the second run confirmed it does not duplicate records. The test suite ran against Django's temporary test database.

## Seed Command Outputs

First run:

```text
$ ./.venv/bin/python manage.py seed_devices
Created: 15
Existing: 0
Current total: 15
```

Second run:

```text
$ ./.venv/bin/python manage.py seed_devices
Created: 0
Existing: 15
Current total: 15
```

## Checks and Tests

```text
$ ./.venv/bin/python manage.py check && ./.venv/bin/python manage.py test
System check identified no issues (0 silenced).
Found 16 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
................
----------------------------------------------------------------------
Ran 16 tests in 1.143s

OK
Destroying test database for alias 'default'...
```

## ORM Demonstration

The requested QuerySets were run with `python manage.py shell`:

```python
Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="monitoring")
```

Observed: 15 records, 11 Online, 5 Routers, 3 in Chennai, and the name search matched `Hyderabad Monitoring Server`. `all()` builds a row selection, `count()` returns a SQL count, and `filter()` adds parameterized `WHERE` conditions through Django's ORM.

## Browser Results

- Dashboard: 15 total, 11 online, 4 offline, 5 locations.
- Inventory: 15 results initially; search for `Chennai` returned 3; Router returned 5; Offline returned 4; Coimbatore + Router + Offline returned 1; Clear restored 15.
- Admin Devices: authenticated change list showed 15 records, search, type/status filters, checkboxes, bulk actions, and Add Device control.
- Add Device: opened the Django Admin creation form. The form was not submitted.

## Screenshots

- [Dashboard totals](dashboard.png)
- [Django Admin Devices and CRUD controls](admin-devices.png)
- [Django Admin Add Device form, top](admin-add-device.png)
- [Django Admin Add Device form, Save controls](admin-add-device-bottom.png)
- [Inventory](inventory.png)
- [Inventory search: Chennai](inventory-search-chennai.png)
- [Inventory type filter: Router](inventory-type-router.png)
- [Inventory status filter: Offline](inventory-status-offline.png)
- [Combined search and filters](inventory-combined-filter.png)

No device records were modified or deleted by the evidence capture. The Add Device form was only opened, not saved.