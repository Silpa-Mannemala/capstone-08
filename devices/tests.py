from io import StringIO
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
	def setUp(self):
		self.device = Device.objects.create(
			device_id='RTR-001',
			device_name='Core Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.0.2.10',
			location='Main Office',
		)

	def test_status_defaults_to_online(self):
		self.assertEqual(self.device.status, Device.Status.ONLINE)

	def test_device_id_must_be_unique(self):
		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				Device.objects.create(
					device_id=self.device.device_id,
					device_name='Duplicate Router',
					device_type=Device.DeviceType.ROUTER,
					ip_address='192.0.2.11',
					location='Branch Office',
				)

	def test_string_representation_is_readable(self):
		self.assertEqual(str(self.device), 'RTR-001 - Core Router (Online)')


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_expected_admin_options(self):
		self.assertTrue(admin.site.is_registered(Device))
		device_admin = admin.site._registry[Device]
		self.assertIsInstance(device_admin, DeviceAdmin)
		self.assertEqual(
			device_admin.list_display,
			('device_id', 'device_name', 'device_type', 'ip_address', 'status', 'location'),
		)
		self.assertEqual(device_admin.search_fields, ('device_id', 'device_name', 'ip_address'))
		self.assertEqual(device_admin.list_filter, ('device_type', 'status'))
		self.assertEqual(device_admin.ordering, ('device_id',))


class DevicePageTests(TestCase):
	def setUp(self):
		Device.objects.create(
			device_id='RTR-001',
			device_name='Core Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.0.2.10',
			status=Device.Status.ONLINE,
			location='Main Office',
		)
		Device.objects.create(
			device_id='SW-002',
			device_name='Access Switch',
			device_type=Device.DeviceType.SWITCH,
			ip_address='192.0.2.20',
			status=Device.Status.OFFLINE,
			location='Main Office',
		)
		Device.objects.create(
			device_id='SRV-003',
			device_name='File Server',
			device_type=Device.DeviceType.SERVER,
			ip_address='192.0.2.30',
			status=Device.Status.ONLINE,
			location='Branch Office',
		)

	def test_dashboard_shows_dynamic_device_counts(self):
		response = self.client.get(reverse('devices:dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['total_devices'], 3)
		self.assertEqual(response.context['online_devices'], 2)
		self.assertEqual(response.context['offline_devices'], 1)
		self.assertEqual(response.context['location_count'], 2)

	def test_inventory_displays_device_fields(self):
		response = self.client.get(reverse('devices:device-list'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['result_count'], 3)
		self.assertContains(response, 'RTR-001')
		self.assertContains(response, 'Core Router')
		self.assertContains(response, '192.0.2.10')
		self.assertContains(response, 'Main Office')

	def test_search_matches_name_id_ip_and_location(self):
		search_cases = (
			('Core Router', 'RTR-001'),
			('SW-002', 'SW-002'),
			('192.0.2.30', 'SRV-003'),
			('Branch Office', 'SRV-003'),
		)
		for search_query, expected_device_id in search_cases:
			with self.subTest(search_query=search_query):
				response = self.client.get(
					reverse('devices:device-list'),
					{'q': search_query},
				)
				self.assertEqual(
					list(response.context['devices'].values_list('device_id', flat=True)),
					[expected_device_id],
				)

	def test_device_type_filter(self):
		response = self.client.get(
			reverse('devices:device-list'),
			{'device_type': Device.DeviceType.ROUTER},
		)

		self.assertEqual(
			list(response.context['devices'].values_list('device_id', flat=True)),
			['RTR-001'],
		)

	def test_status_filter(self):
		response = self.client.get(
			reverse('devices:device-list'),
			{'status': Device.Status.OFFLINE},
		)

		self.assertEqual(
			list(response.context['devices'].values_list('device_id', flat=True)),
			['SW-002'],
		)

	def test_filters_are_safe_and_preserved_in_form(self):
		response = self.client.get(
			reverse('devices:device-list'),
			{
				'q': 'Core',
				'device_type': 'not-a-device-type',
				'status': 'not-a-status',
			},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['search_query'], 'Core')
		self.assertEqual(response.context['selected_device_type'], '')
		self.assertEqual(response.context['selected_status'], '')
		self.assertContains(response, 'value="Core"')

	def test_inventory_empty_state(self):
		Device.objects.all().delete()
		response = self.client.get(reverse('devices:device-list'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['result_count'], 0)
		self.assertContains(response, 'No devices found')


class SeedDevicesCommandTests(TestCase):
	def run_seed_command(self):
		output = StringIO()
		call_command('seed_devices', stdout=output)
		return output.getvalue()

	def test_seed_creates_requested_counts_and_supports_orm_filters(self):
		output = self.run_seed_command()

		self.assertIn('Created: 15', output)
		self.assertIn('Existing: 0', output)
		self.assertIn('Current total: 15', output)
		self.assertEqual(Device.objects.count(), 15)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
		self.assertEqual(Device.objects.values('location').distinct().count(), 5)
		self.assertEqual(Device.objects.filter(location='Chennai').count(), 3)
		self.assertEqual(Device.objects.filter(device_name__icontains='monitoring').count(), 1)

	def test_seed_command_is_idempotent(self):
		self.run_seed_command()
		output = self.run_seed_command()

		self.assertIn('Created: 0', output)
		self.assertIn('Existing: 15', output)
		self.assertIn('Current total: 15', output)
		self.assertEqual(Device.objects.count(), 15)

	def test_seed_command_preserves_existing_learner_record(self):
		learner_device = Device.objects.create(
			device_id='LEARNER-KEEP-01',
			device_name='Learner-owned monitoring node',
			device_type=Device.DeviceType.SERVER,
			ip_address='192.168.50.10',
			status=Device.Status.OFFLINE,
			location='Learner Lab',
		)

		output = self.run_seed_command()
		learner_device.refresh_from_db()

		self.assertIn('Created: 15', output)
		self.assertIn('Current total: 16', output)
		self.assertEqual(learner_device.device_name, 'Learner-owned monitoring node')
		self.assertEqual(learner_device.device_type, Device.DeviceType.SERVER)
		self.assertEqual(learner_device.ip_address, '192.168.50.10')
		self.assertEqual(learner_device.status, Device.Status.OFFLINE)
		self.assertEqual(learner_device.location, 'Learner Lab')


class SeededAdminTests(TestCase):
	def setUp(self):
		call_command('seed_devices', stdout=StringIO())
		admin_user = get_user_model().objects.create_superuser(
			username='seed-test-admin',
			email='seed-test@example.test',
			password='temporary-test-password',
		)
		self.client.force_login(admin_user)
		self.changelist_url = reverse('admin:devices_device_changelist')

	def test_admin_search_matches_device_id_name_and_ip(self):
		search_cases = ('SRV-CHN-001', 'Chennai DNS Server', '10.10.2.10')
		for search_query in search_cases:
			with self.subTest(search_query=search_query):
				response = self.client.get(self.changelist_url, {'q': search_query})
				self.assertEqual(response.status_code, 200)
				self.assertEqual(
					list(response.context['cl'].result_list.values_list('device_id', flat=True)),
					['SRV-CHN-001'],
				)

	def test_admin_type_and_status_filters(self):
		response = self.client.get(
			self.changelist_url,
			{
				'device_type__exact': Device.DeviceType.ROUTER,
				'status__exact': Device.Status.OFFLINE,
			},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(
			list(response.context['cl'].result_list.values_list('device_id', flat=True)),
			['RTR-CBE-001'],
		)
