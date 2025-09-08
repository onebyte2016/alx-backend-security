# from django.utils import timezone
# from django.http import HttpResponseForbidden
# from .models import RequestLog, BlockedIP


# class IPTrackingMiddleware:
#     """
#     Middleware to log IP address, timestamp, and path of each request,
#     and block requests from blacklisted IPs.
#     """

#     def __init__(self, get_response):
#         self.get_response = get_response

#     def __call__(self, request):
#         ip = self.get_client_ip(request)

#         # Log the request
#         RequestLog.objects.create(
#             ip_address=ip,
#             timestamp=timezone.now(),
#             path=request.path,
#         )

#         # Block request if IP is blacklisted
#         if BlockedIP.objects.filter(ip_address=ip).exists():
#             return HttpResponseForbidden("Your IP has been blocked.")

#         return self.get_response(request)

#     def get_client_ip(self, request):
#         """Extract client IP from request headers or META"""
#         x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
#         if x_forwarded_for:
#             return x_forwarded_for.split(",")[0].strip()
#         return request.META.get("REMOTE_ADDR")


import requests
from django.core.cache import cache
from django.utils import timezone
from django.http import HttpResponseForbidden
from .models import RequestLog, BlockedIP


class IPTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = self.get_client_ip(request)

        # Block if blacklisted
        if BlockedIP.objects.filter(ip_address=ip).exists():
            return HttpResponseForbidden("Your IP is blocked.")

        # Check cache first
        geo_data = cache.get(f"geo:{ip}")
        if not geo_data:
            try:
                response = requests.get(f"https://ipapi.co/{ip}/json/")
                if response.status_code == 200:
                    data = response.json()
                    geo_data = {
                        "country": data.get("country_name"),
                        "city": data.get("city"),
                    }
                else:
                    geo_data = {"country": None, "city": None}

                # Cache result for 24 hours
                cache.set(f"geo:{ip}", geo_data, 86400)
            except Exception:
                geo_data = {"country": None, "city": None}

        # Log request
        RequestLog.objects.create(
            ip_address=ip,
            timestamp=timezone.now(),
            path=request.path,
            country=geo_data.get("country"),
            city=geo_data.get("city"),
        )

        return self.get_response(request)

    def get_client_ip(self, request):
        """Extract client IP from headers or request META."""
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")
