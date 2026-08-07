from django.views import View
from django.shortcuts import render
from core.mixins import StaffRequiredMixin
from payments.models import Payment

class AdminPaymentListView(StaffRequiredMixin, View):
    template_name = 'payments/payment_list.html'

    def get(self, request, *args, **kwargs):
        payments = Payment.objects.select_related('member__user', 'membership__fitness_plan').all().order_by('-payment_date')
        return render(request, self.template_name, {'payments': payments})
