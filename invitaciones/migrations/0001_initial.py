import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Invitacion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(help_text="Se usa en el enlace público de la invitación.", max_length=100, unique=True)),
                ("nombre_pareja", models.CharField(help_text="Ejemplo: Ana y Carlos", max_length=160)),
                ("fecha_boda", models.DateTimeField()),
                ("nombre_salon", models.CharField(max_length=160)),
                ("direccion_salon", models.TextField()),
                ("url_mapa", models.URLField(blank=True, help_text="Enlace de Google Maps u otro mapa")),
                ("protocolo", models.TextField(blank=True, help_text="Vestimenta, horario de llegada u otras indicaciones")),
                ("informacion_regalos", models.TextField(blank=True)),
                ("mensaje", models.TextField(blank=True)),
                ("activa", models.BooleanField(default=True)),
                ("creada", models.DateTimeField(auto_now_add=True)),
            ],
            options={"db_table": "invitaciones_invitacion", "ordering": ["-fecha_boda"], "verbose_name": "invitación", "verbose_name_plural": "invitaciones"},
        ),
        migrations.CreateModel(
            name="Confirmacion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("codigo", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("nombre_invitado", models.CharField(max_length=160)),
                ("correo", models.EmailField(blank=True, max_length=254)),
                ("estado", models.CharField(choices=[("asistire", "Sí, asistiré"), ("no_asistire", "No podré asistir")], max_length=20)),
                ("cantidad_personas", models.PositiveSmallIntegerField(default=1)),
                ("comentario", models.TextField(blank=True)),
                ("creada", models.DateTimeField(auto_now_add=True)),
                ("invitacion", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="confirmaciones", to="invitaciones.invitacion")),
            ],
            options={"db_table": "invitaciones_confirmacion", "ordering": ["-creada"], "verbose_name": "confirmación", "verbose_name_plural": "confirmaciones"},
        ),
    ]
