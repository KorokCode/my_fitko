from django.utils import timezone
from datetime import datetime, timedelta
from .models import Streak

class CaptureActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.user.is_authenticated:
            # my_user = request.user
            # actual_time = timezone.now()
            old_date = request.user.last_login
            

            request.user.last_login = timezone.now() + timedelta(hours=2)
            request.user.save(update_fields=["last_login"])

            # if old_date != request.user.last_login.date():
            #     streaks = Streak.objects.get(user_id_id = request.user)
            #     streaks.today = False
            #     streaks.save(update_fields=["today"])

        response = self.get_response(request)
        return response
