from django.urls import path
from .views import *

urlpatterns = [
    path("", record_page, name="record_page"),
    path("update-profile/", update_profile, name="update_profile"),
    path("api/profile-info/", profile_info, name="profile_info"),
    path("edit-prescription/", edit_prescription_page, name="edit_page"),
    path("api/upload-audio/", AudioUploadView.as_view(), name="upload_audio"),
    path("signup/", signup_view, name="signup"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
]