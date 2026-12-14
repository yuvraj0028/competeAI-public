from rest_framework import serializers
from waitlist.models import WaitlistEntry

class WaitlistEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = WaitlistEntry
        fields = ['email', 'first_name', 'last_name', 'organization_name']
        
    def validate_email(self, value):
        # We allow a normal return if it exists in the model, but we handle the duplicate explicitly in the service layer
        return value.lower().strip()
