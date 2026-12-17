from django.shortcuts import render
from django.http import HttpResponse,JsonResponse

# Create your views here.

def students(request):
    data = {
        "id":1,
        "name":"sumon"
    }
    # return HttpResponse('<h2>hellow world</h2>')
    return JsonResponse(data)

