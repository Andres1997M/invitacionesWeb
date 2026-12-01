from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("invitacion/<slug:slug>/", views.invitacion_publica, name="invitacion_publica"),
]
