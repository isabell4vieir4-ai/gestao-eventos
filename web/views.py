from django.shortcuts import render


def home(request):
    # mostra a página inicial
    return render(request, 'web/home.html')