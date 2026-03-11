from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Avg, Count, Q
from django.utils import timezone
from datetime import timedelta
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from rest_framework.decorators import api_view
from .forms import SignupForm, EmergencyContactForm
from .models import Device, Incident, EmergencyContact
import pandas as pd
import joblib
import os
from twilio.rest import Client

# Create your views here.==================================================================================

model_path = os.path.join(settings.BASE_DIR, "ai_model", "distress_model.pkl")

model = joblib.load(model_path)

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

#<===--Dashboard--===> 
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

#<=====-->api/alert/--=======> 
@api_view(['POST'])
def alert_api(request):

    device_id = request.data.get('device_id')
    bpm = request.data.get('bpm', 0)
    fall = request.data.get('fall', False)
    sos = request.data.get('sos', False)
    latitude = request.data.get('latitude')
    longitude = request.data.get('longitude')
    accel = request.data.get("accel", 0)

    fall = str(fall).lower() == "true"
    sos = str(sos).lower() == "true"    

    if not device_id:
        return Response(
            {"error": "device_id is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Auto-create device safely
    device, created = Device.objects.get_or_create(device_id=device_id)
    
    data = pd.DataFrame([{
        "bpm": bpm,
        "fall": fall,
        "sos": sos,
        "accel": accel
        }])
    
    prediction = model.predict(data)[0]

    THREAT_MAP = {
        "SAFE": 0,
        "WARNING": 1,
        "HIGH RISK": 2,
        "CRITICAL": 3
        }
    
    threat_level = THREAT_MAP.get(prediction, 0)

    incident = Incident.objects.create(
        device=device,
        bpm=bpm,
        fall=fall,
        sos=sos,
        latitude=latitude,
        longitude=longitude,
        threat_level=threat_level
    )

    # 🚨 SEND SMS IF CRITICAL
    if prediction == "CRITICAL":
        send_emergency_sms(latitude, longitude)

    print("📡 DATA RECEIVED:", request.data)
    

    return JsonResponse({
    "status": "success",
    "ai_result": prediction,
    "threat_level": threat_level
})


def contact_view(request):
    return HttpResponse("contact page")

def profile_view(request):
    return HttpResponse("profile page")

# <=========--api/latest , api/incident--=========>
def latest_data(request):
    data = Incident.objects.last()

    if not data:
        return JsonResponse({"no_data": True})

    return JsonResponse({
        "device_id": data.device.device_id,
        "bpm": data.bpm,
        "fall": data.fall,
        "sos": data.sos,
        "latitude": data.latitude,
        "longitude": data.longitude,
        "threat_level": data.threat_level,
        "timestamp": data.timestamp.strftime("%Y-%m-%d %H:%M:%S")
    })


def incident_list(request):
    data = Incident.objects.order_by("-timestamp")[:30]

    incidents = []
    for d in data:
        incidents.append({
            "device_id": d.device.device_id,
            "bpm": d.bpm,
            "fall": d.fall,
            "sos": d.sos,
            "threat_level": d.threat_level,
            "timestamp": d.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        })

    return JsonResponse(incidents, safe=False)


@login_required
def profile_view(request):
    stats = Incident.objects.aggregate(
        avg_bpm=Avg('bpm'),
        total_falls=Count('id', filter=Q(fall=True)),
        total_sos=Count('id', filter=Q(sos=True)),
    )
    total_contacts = EmergencyContact.objects.filter(user=request.user).count()
    context = {
        'stats': stats,
        'total_contacts': total_contacts,
        'user': request.user,
    }
    return render(request, 'profile.html', context)

# ─── CONTACTS ─────────────────────────────────────────────────────────────────

@login_required
def contacts_view(request):
    contacts = EmergencyContact.objects.filter(user=request.user)
    form = EmergencyContactForm()
    return render(request, 'contacts.html', {'contacts': contacts, 'form': form})


@login_required
def add_contact(request):
    if request.method == 'POST':
        form = EmergencyContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.user = request.user
            contact.save()
            messages.success(request, 'Contact added successfully.')
        else:
            messages.error(request, 'Invalid contact data.')
    return redirect('contacts')


@login_required
def edit_contact(request, pk):
    contact = get_object_or_404(EmergencyContact, pk=pk, user=request.user)
    if request.method == 'POST':
        form = EmergencyContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contact updated.')
        else:
            messages.error(request, 'Invalid data.')
    return redirect('contacts')


@login_required
def delete_contact(request, pk):
    contact = get_object_or_404(EmergencyContact, pk=pk, user=request.user)
    if request.method == 'POST':
        contact.delete()
        messages.success(request, 'Contact deleted.')
    return redirect('contacts')


#sms sending logic===================================================

def send_emergency_sms(lat,lon):
    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    phone_number = settings.TWILIO_PHONE_RECIVER 
    To_number =settings.TWILIO_PHONE
    location_link = f"https://www.google.com/maps?q={lat},{lon}"
    message = f"""
🚨 SAFETY ALERT 🚨
Critical situation detected!
Location:
{location_link}
"""

    message = client.messages.create( body=message, from_=To_number, to=phone_number )

    print("📩 Twilio SMS Sent:", message.sid)