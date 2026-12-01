from django.shortcuts import render


class Pagina404AmigableMiddleware:
    """Reemplaza el 404 técnico de desarrollo por la página pública amigable."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code == 404:
            return render(request, "404.html", status=404)
        return response
