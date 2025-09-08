from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from ratelimit.decorators import ratelimit


def user_or_ip(group, request):
    if request.user.is_authenticated:
        return str(request.user.pk)  # limit per user
    return request.META.get("REMOTE_ADDR")  # fallback to IP


@csrf_exempt
@ratelimit(key=user_or_ip, rate="10/m", method="POST", block=True)  # Authenticated users
@ratelimit(key="ip", rate="5/m", method="POST", block=True)         # Anonymous users
def login_view(request):
    if request.method == "POST":
        # Example authentication flow
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Dummy response for now
        return JsonResponse({"message": f"Login attempt for {username}"})

    return JsonResponse({"error": "Only POST allowed"}, status=405)



# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from ratelimit.decorators import ratelimit



# @csrf_exempt
# @ratelimit(key="user_or_ip", rate="10/m", method="POST", block=True)  # Authenticated users
# @ratelimit(key="ip", rate="5/m", method="POST", block=True)          # Anonymous users
# def login_view(request):
#     if request.method == "POST":
#         # Example authentication flow
#         username = request.POST.get("username")
#         password = request.POST.get("password")

#         # Dummy response for now
#         return JsonResponse({"message": f"Login attempt for {username}"})

#     return JsonResponse({"error": "Only POST allowed"}, status=405)


# def user_or_ip(group, request):
#     if request.user.is_authenticated:
#         return str(request.user.pk)  # limit per user
#     return request.META.get("REMOTE_ADDR")  # fallback to IP
