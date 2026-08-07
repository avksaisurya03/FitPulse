import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.contrib.auth import get_user_model
from attendance.services import AttendanceService

User = get_user_model()

@method_decorator(csrf_exempt, name='dispatch')
class QRAttendanceAPIView(View):
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON.'}, status=400)

        qr_token = data.get('qr_token')
        trainer_user_id = data.get('trainer_user_id')

        if not qr_token or not trainer_user_id:
            return JsonResponse({'status': 'error', 'message': 'Missing fields.'}, status=400)

        try:
            trainer_user = User.objects.get(id=trainer_user_id)
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Scan Denied: Invalid Trainer User ID.'}, status=404)

        method_raw = data.get('method', 'QR_SCAN')
        method_mapping = {
            'QR Scan': 'QR_SCAN',
            'Name Search': 'NAME_SEARCH',
            'Membership ID': 'MEMBERSHIP_ID',
            'QR_SCAN': 'QR_SCAN',
            'NAME_SEARCH': 'NAME_SEARCH',
            'MEMBERSHIP_ID': 'MEMBERSHIP_ID'
        }
        check_in_method = method_mapping.get(method_raw, 'QR_SCAN')

        result = AttendanceService.mark_attendance(qr_token, trainer_user, check_in_method=check_in_method)
        
        status_code = result.pop('code', 200)
        return JsonResponse(result, status=status_code)
