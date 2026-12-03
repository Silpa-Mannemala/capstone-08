from django.core.management.base import BaseCommand
from devices.models import Device


SEED_DEVICES = (
	('RTR-CHN-001', 'Chennai Core Router', Device.DeviceType.ROUTER, '10.10.1.1', Device.Status.ONLINE, 'Chennai'),
	('RTR-BLR-001', 'Bengaluru WAN Router', Device.DeviceType.ROUTER, '10.20.1.1', Device.Status.ONLINE, 'Bengaluru'),
	('RTR-HYD-001', 'Hyderabad Edge Router', Device.DeviceType.ROUTER, '10.30.1.1', Device.Status.ONLINE, 'Hyderabad'),
	('RTR-CBE-001', 'Coimbatore Branch Router', Device.DeviceType.ROUTER, '10.40.1.1', Device.Status.OFFLINE, 'Coimbatore'),
	('RTR-MUM-001', 'Mumbai Data Center Router', Device.DeviceType.ROUTER, '10.50.1.1', Device.Status.ONLINE, 'Mumbai'),
	('SW-CHN-001', 'Chennai Distribution Switch', Device.DeviceType.SWITCH, '10.10.1.2', Device.Status.ONLINE, 'Chennai'),
	('SW-BLR-001', 'Bengaluru Access Switch', Device.DeviceType.SWITCH, '10.20.1.2', Device.Status.OFFLINE, 'Bengaluru'),
	('SW-HYD-001', 'Hyderabad Core Switch', Device.DeviceType.SWITCH, '10.30.1.2', Device.Status.ONLINE, 'Hyderabad'),
	('SW-CBE-001', 'Coimbatore Access Switch', Device.DeviceType.SWITCH, '10.40.1.2', Device.Status.ONLINE, 'Coimbatore'),
	('SW-MUM-001', 'Mumbai Aggregation Switch', Device.DeviceType.SWITCH, '10.50.1.2', Device.Status.OFFLINE, 'Mumbai'),
	('SRV-CHN-001', 'Chennai DNS Server', Device.DeviceType.SERVER, '10.10.2.10', Device.Status.ONLINE, 'Chennai'),
	('SRV-BLR-001', 'Bengaluru Database Server', Device.DeviceType.SERVER, '10.20.2.20', Device.Status.ONLINE, 'Bengaluru'),
	('SRV-HYD-001', 'Hyderabad Monitoring Server', Device.DeviceType.SERVER, '10.30.2.30', Device.Status.ONLINE, 'Hyderabad'),
	('SRV-CBE-001', 'Coimbatore Backup Server', Device.DeviceType.SERVER, '10.40.2.40', Device.Status.OFFLINE, 'Coimbatore'),
	('SRV-MUM-001', 'Mumbai Application Server', Device.DeviceType.SERVER, '10.50.2.50', Device.Status.ONLINE, 'Mumbai'),
)


class Command(BaseCommand):
	help = 'Create the predefined NetPulse devices without changing existing records.'

	def handle(self, *args, **options):
		created_count = 0
		existing_count = 0

		for device_id, device_name, device_type, ip_address, status, location in SEED_DEVICES:
			_, created = Device.objects.get_or_create(
				device_id=device_id,
				defaults={
					'device_name': device_name,
					'device_type': device_type,
					'ip_address': ip_address,
					'status': status,
					'location': location,
				},
			)
			if created:
				created_count += 1
			else:
				existing_count += 1

		self.stdout.write(f'Created: {created_count}')
		self.stdout.write(f'Existing: {existing_count}')
		self.stdout.write(f'Current total: {Device.objects.count()}')