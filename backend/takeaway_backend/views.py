from django.http import JsonResponse


def health(request):
    """Health check endpoint for the takeaway system backend."""
    return JsonResponse({"status": "ok", "message": "Takeaway System Backend Running"})
