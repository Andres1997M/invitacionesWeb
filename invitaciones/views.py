from uuid import UUID

from django.contrib import messages
from django.core.mail import send_mail
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.utils.http import urlencode
import logging

from .forms import ConfirmacionForm
from .models import Confirmacion, Invitacion, Invitado

logger = logging.getLogger(__name__)


def pagina_no_encontrada(request, exception=None):
    return render(request, "404.html", status=404)


def pantalla_gracias(request, invitacion, invitado, confirmacion):
    return render(request, "invitaciones/gracias_confirmacion.html", {
        "invitacion": invitacion,
        "invitado": invitado,
        "confirmacion": confirmacion,
    })


def confirmaciones_cerradas(invitacion):
    return bool(
        invitacion.fecha_limite_rsvp
        and timezone.localdate() >= invitacion.fecha_limite_rsvp
    )


def pantalla_cierre(request, invitacion, invitado):
    return render(request, "invitaciones/gracias_confirmacion.html", {
        "invitacion": invitacion,
        "invitado": invitado,
        "confirmacion": None,
        "rsvp_cerrado": True,
    })


@never_cache
def inicio(request):
    guest_token = (request.GET.get("invitado") or "").strip()
    invitado = None
    link_invalido = False
    if guest_token:
        try:
            invitado = Invitado.objects.select_related("invitacion").filter(
                codigo=UUID(guest_token), activo=True, invitacion__activa=True
            ).first()
        except (ValueError, TypeError):
            invitado = None
        invitacion = invitado.invitacion if invitado else None
        link_invalido = invitado is None
    else:
        invitacion = None
    if invitado:
        confirmacion = invitado.confirmaciones.first()
        if confirmacion:
            return pantalla_gracias(request, invitado.invitacion, invitado, confirmacion)
        if confirmaciones_cerradas(invitado.invitacion):
            return pantalla_cierre(request, invitado.invitacion, invitado)
    return render(request, "invitaciones/inicio.html", {
        "invitacion": invitacion,
        "invitado": invitado,
        "destinatario": invitado.nombre if invitado else "",
        "link_invalido": link_invalido,
        "requiere_invitado": not guest_token,
    })


@never_cache
def invitacion_publica(request, slug):
    invitacion = get_object_or_404(Invitacion, slug=slug, activa=True)
    guest_token = (request.GET.get("invitado") or "").strip()
    try:
        guest_code = UUID(guest_token)
    except (ValueError, TypeError, AttributeError):
        raise Http404("Se requiere un enlace personal válido.")
    invitado = get_object_or_404(
        Invitado.objects.select_related("invitacion"),
        codigo=guest_code,
        invitacion=invitacion,
        activo=True,
    )
    url_presentacion = f"{reverse('invitacion_publica', kwargs={'slug': invitacion.slug})}?{urlencode({'invitado': invitado.codigo})}"
    confirmacion_previa = invitado.confirmaciones.first()
    if confirmacion_previa:
        return pantalla_gracias(request, invitacion, invitado, confirmacion_previa)
    rsvp_cerrado = confirmaciones_cerradas(invitacion)
    if rsvp_cerrado:
        return pantalla_cierre(request, invitacion, invitado)
    if request.method == "POST" and not rsvp_cerrado:
        form = ConfirmacionForm(request.POST, instance=confirmacion_previa, cupo_personas=invitado.cupo_personas)
        if form.is_valid():
            confirmacion = form.save(commit=False)
            confirmacion.invitacion = invitacion
            confirmacion.invitado = invitado
            confirmacion.nombre_invitado = invitado.nombre
            confirmacion.correo = ""
            confirmacion.save()
            if invitacion.correo_notificaciones:
                asistencia = confirmacion.get_estado_display()
                personas = confirmacion.cantidad_personas if confirmacion.estado == Confirmacion.Estado.ASISTIRE else 0
                cuerpo = (
                    f"El invitado {invitado.nombre} respondió a la invitación de {invitacion.nombre_pareja}.\n\n"
                    f"Respuesta: {asistencia}\n"
                    f"Personas: {personas}\n"
                    f"Mensaje: {confirmacion.comentario or 'Sin mensaje'}"
                )
                try:
                    send_mail(
                        subject=f"Confirmación de asistencia: {invitado.nombre}",
                        message=cuerpo,
                        from_email=None,
                        recipient_list=[invitacion.correo_notificaciones],
                        fail_silently=False,
                    )
                except Exception:
                    logger.exception("No se pudo enviar la notificación de confirmación.")
                    messages.warning(request, "Tu respuesta se guardó, pero no se pudo enviar el aviso por correo.")
            else:
                messages.warning(request, "Tu respuesta se guardó, pero el correo de notificaciones aún no está configurado.")
            return redirect(url_presentacion)
    elif not rsvp_cerrado:
        form = ConfirmacionForm(instance=confirmacion_previa, cupo_personas=invitado.cupo_personas)
    else:
        form = None
    return render(request, "invitaciones/invitacion.html", {
        "invitacion": invitacion,
        "invitado": invitado,
        "form": form,
        "momentos": invitacion.momentos.all(),
        "momento_iglesia": invitacion.momentos.filter(orden=0).first(),
        "momento_recepcion": invitacion.momentos.filter(orden=1).first(),
        "colores_evitar": invitacion.colores_evitar.all(),
        "ejemplos_vestimenta": invitacion.ejemplos_vestimenta.all(),
        "cupo_personas": invitado.cupo_personas,
        "rsvp_cerrado": rsvp_cerrado,
    })
