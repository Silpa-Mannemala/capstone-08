from django.db.models import Q
from django.shortcuts import render
from .models import Device


def dashboard(request):
	devices = Device.objects.all()
	context = {
		'total_devices': devices.count(),
		'online_devices': devices.filter(status=Device.Status.ONLINE).count(),
		'offline_devices': devices.filter(status=Device.Status.OFFLINE).count(),
		'location_count': devices.values('location').distinct().count(),
		'recent_devices': devices.order_by('-created_at')[:5],
	}
	return render(request, 'devices/dashboard.html', context)


def device_list(request):
	search_query = request.GET.get('q', '').strip()
	device_type = request.GET.get('device_type', '').strip()
	status = request.GET.get('status', '').strip()

	if device_type not in Device.DeviceType.values:
		device_type = ''
	if status not in Device.Status.values:
		status = ''

	devices = Device.objects.all()
	if search_query:
		devices = devices.filter(
			Q(device_name__icontains=search_query)
			| Q(device_id__icontains=search_query)
			| Q(ip_address__icontains=search_query)
			| Q(location__icontains=search_query)
		)
	if device_type:
		devices = devices.filter(device_type=device_type)
	if status:
		devices = devices.filter(status=status)

	devices = devices.order_by('device_id')
	context = {
		'devices': devices,
		'result_count': devices.count(),
		'search_query': search_query,
		'selected_device_type': device_type,
		'selected_status': status,
		'device_types': Device.DeviceType.choices,
		'status_choices': Device.Status.choices,
	}
	return render(request, 'devices/device_list.html', context)
