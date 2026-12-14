from rest_framework_simplejwt.authentication import JWTAuthentication

class CookieJWTAuthentication(JWTAuthentication):
    """
    Custom authentication class that reads the JWT from a cookie
    if the Authorization header is missing.
    """
    def authenticate(self, request):
        header = self.get_header(request)
        
        if header is None:
            # Look for the token in cookies
            raw_token = request.COOKIES.get('access_token')
            if raw_token is None:
                return None
            
            try:
                validated_token = self.get_validated_token(raw_token)
                return self.get_user(validated_token), validated_token
            except Exception:
                # If the token in the cookie is invalid or expired, 
                # we return None to let DRF continue (important for AllowAny views)
                return None
            
        return super().authenticate(request)
