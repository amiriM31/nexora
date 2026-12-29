from django.http import HttpResponse

def index(request):
    return HttpResponse('NEXORA - marketplace app ready.')
