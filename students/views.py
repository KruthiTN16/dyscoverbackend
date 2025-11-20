# students/views.py
from django.http import JsonResponse

def index(request):
    return JsonResponse({"ok": True, "app": "students"})
