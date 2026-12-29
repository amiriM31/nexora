from django.http import HttpResponse

def index(request):
    return HttpResponse('NEXORA - integrations app ready.')
