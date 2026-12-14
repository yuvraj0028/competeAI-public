from django.urls import path
from waitlist.views import WaitlistEntryView

app_name = 'waitlist'

urlpatterns = [
    path('join/', WaitlistEntryView.as_view(), name='join'),
]
