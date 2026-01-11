from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.urls import reverse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import *
from .utils import *
from .forms import *
import json

@login_required
def profile_info(request):
    p = request.user.doctor_profile
    return JsonResponse({
        "first_name": request.user.first_name,
        "last_name": request.user.last_name,
        "registration_number": p.registration_number,
        "signature": request.build_absolute_uri(p.signature.url) if p.signature else None
    })

def signup_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        p1 = request.POST.get("password1")
        p2 = request.POST.get("password2")

        if p1 != p2:
            return render(request,"prescription/signup.html",{"error":"Passwords do not match"})

        # username = email prefix before @
        username = email.split("@")[0]

        user = User.objects.create_user(username=username, email=email, password=p1)
        login(request, user)
        return redirect('record_page')   # redirect after creating account

    return render(request,"prescription/signup.html")

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")  # email input
        password = request.POST.get("password")

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )
        except User.DoesNotExist:
            user = None

        if user:
            login(request, user)
            next_url = request.GET.get("next") or reverse("record_page")
            return redirect(next_url)

        return render(request, "prescription/login.html", {
            "error": "Invalid email or password"
        })

    return render(request, "prescription/login.html")

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def update_profile(request):
    if request.method == "POST":
        profile = request.user.doctor_profile

        profile.registration_number = request.POST.get("registration_number")
        profile.clinic_name = request.POST.get("clinic_name")
        profile.clinic_address = request.POST.get("clinic_address")

        firstname = request.POST.get("first_name")
        lastname = request.POST.get("last_name")

        request.user.first_name = firstname
        request.user.last_name = lastname
        request.user.save()  # <-- important for name update

        if request.FILES.get("signature"):
            profile.signature = request.FILES["signature"]

        profile.save()
        return redirect('record_page')

@login_required
def record_page(request):
    return render(request, "prescription/record.html")

@login_required
def edit_prescription_page(request):
    profile = getattr(request.user, "doctor_profile", None)
    doctor = {
        "name": request.user.get_full_name() or request.user.username,
        "registration_number": profile.registration_number if profile else None,
        "clinic_name": profile.clinic_name if profile else None,
        "clinic_address": profile.clinic_address if profile else None,
        "signature": request.build_absolute_uri(profile.signature.url) if profile and profile.signature else None
    }
    return render(request, "prescription/edit.html", {"doctor_profile_json": json.dumps(doctor)})

class AudioUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]   # require login to use API
    def post(self, request):
        audio = request.FILES.get("audio")
        if not audio:
            return Response({"error":"No audio provided"},status=400)

        # Save file
        record = AudioRecord.objects.create(audio_file=audio)

        # Step 1: Whisper transcription
        transcript = transcribe_audio(record.audio_file.path)
        record.transcript = transcript
        record.save()

        # Step 2: Generate structured prescription JSON
        json_data = generate_prescription_from_transcript(transcript)
        profile = getattr(request.user, "doctor_profile", None)

        doctor_info = {
            "name": request.user.get_full_name() or request.user.username,
            "registration_number": profile.registration_number if profile else None,
            "clinic_name": profile.clinic_name if profile else None,
            "clinic_address": profile.clinic_address if profile else None,
            # absolute URL for signature so frontend can render <img src="...">
            "signature": request.build_absolute_uri(profile.signature.url) if profile and profile.signature else None
        }

        # ensure json_data has a dict under 'doctor'
        if not isinstance(json_data.get("doctor"), dict):
            json_data["doctor"] = doctor_info
        else:
            # fill any missing doctor fields from profile (without overwriting extracted values)
            for k, v in doctor_info.items():
                if not json_data["doctor"].get(k):
                    json_data["doctor"][k] = v

        # save prescription with merged JSON
        Prescription.objects.create(json_data=json_data)

        return Response(json_data, status=200)
