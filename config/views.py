from django.shortcuts import render, redirect

def index(request):
    if request.user.is_authenticated:
        return redirect('exam_list')
    return redirect('login')
