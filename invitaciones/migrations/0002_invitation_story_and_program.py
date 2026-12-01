from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("invitaciones", "0001_initial")]

    operations = [
        migrations.AddField("invitacion", "fecha_limite_rsvp", models.DateField(blank=True, null=True)),
        migrations.AddField("invitacion", "foto_portada_url", models.URLField(blank=True, help_text="URL de la foto principal de la pareja")),
        migrations.AddField("invitacion", "foto_cierre_url", models.URLField(blank=True, help_text="URL de la foto de cierre")),
        migrations.AddField("invitacion", "frase_cierre", models.CharField(blank=True, default="Con cariño", max_length=200)),
        migrations.CreateModel(
            name="Recuerdo",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("anio", models.PositiveSmallIntegerField()),
                ("titulo", models.CharField(max_length=100)),
                ("descripcion", models.TextField(blank=True)),
                ("foto_url", models.URLField(blank=True)),
                ("orden", models.PositiveSmallIntegerField(default=0)),
                ("invitacion", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="recuerdos", to="invitaciones.invitacion")),
            ],
            options={"db_table": "invitaciones_recuerdo", "ordering": ["orden", "anio"], "verbose_name": "recuerdo de la historia", "verbose_name_plural": "historia de la pareja"},
        ),
        migrations.CreateModel(
            name="Momento",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("hora", models.TimeField()),
                ("titulo", models.CharField(max_length=100)),
                ("descripcion", models.CharField(blank=True, max_length=200)),
                ("icono", models.CharField(blank=True, help_text="Emoji opcional, por ejemplo 💍", max_length=8)),
                ("orden", models.PositiveSmallIntegerField(default=0)),
                ("invitacion", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="momentos", to="invitaciones.invitacion")),
            ],
            options={"db_table": "invitaciones_momento", "ordering": ["orden", "hora"], "verbose_name": "momento del cronograma", "verbose_name_plural": "cronograma"},
        ),
    ]
