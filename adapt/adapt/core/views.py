from django.shortcuts import render,redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .forms import SignupForm
from rest_framework.response import Response
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Device, Incident
from rest_framework import status
from rest_framework.decorators import api_view

# Create your views here.
# login logic 
def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')

# signup logic 
def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            user.save()
            return redirect('login')
    else:
        form = SignupForm()

    return render(request, 'signup.html', {'form': form})

# Dashboard 
@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

def home(request):
    return redirect('login')

# Thread  logic 
def calculate_threat(bpm, fall, sos):
    if sos:
        return 3
    if bpm and bpm > 180 and fall:
        return 2
    if bpm and bpm > 130:
        return 1
    return 0

# api/alert/ system 
@api_view(['POST'])
def alert_api(request):

    device_id = request.data.get('device_id')
    bpm = request.data.get('bpm', 0)
    fall = request.data.get('fall', False)
    sos = request.data.get('sos', False)
    latitude = request.data.get('latitude')
    longitude = request.data.get('longitude')

    if not device_id:
        return Response(
            {"error": "device_id is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Auto-create device safely
    device, created = Device.objects.get_or_create(device_id=device_id)

    threat_level = calculate_threat(bpm, fall, sos)

    incident = Incident.objects.create(
        device=device,
        bpm=bpm,
        fall=fall,
        sos=sos,
        latitude=latitude,
        longitude=longitude,
        threat_level=threat_level
    )

    return Response({
        "message": "Incident recorded",
        "threat_level": threat_level
    })
