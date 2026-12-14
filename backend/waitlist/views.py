from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.throttling import ScopedRateThrottle

from waitlist.serializers import WaitlistEntrySerializer
from waitlist.services.services import WaitlistService
from waitlist.exceptions import WaitlistError
from compete_ai.api_response import api_success, api_created, api_error

class WaitlistEntryView(APIView):
    """
    POST /api/v1/waitlist/join/
    
    Creates a new waitlist entry.
    """
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'
    
    def post(self, request):
        serializer = WaitlistEntrySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        try:
            entry = WaitlistService().join_waitlist(
                email=data['email'],
                first_name=data['first_name'],
                last_name=data.get('last_name', ''),
                organization_name=data['organization_name']
            )
        except WaitlistError as e:
            return api_error(str(e))
            
        return api_created(message="Successfully joined the waitlist. We will be in touch soon!")
