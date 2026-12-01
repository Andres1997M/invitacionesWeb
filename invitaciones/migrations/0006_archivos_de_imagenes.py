from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("invitaciones", "0005_foto_inicio")]

    operations = [
        migrations.AddField(
            model_name="invitacion",
            name="foto_portada",
            field=models.ImageField(blank=True, upload_to="portadas_invitacion/", verbose_name="Foto de portada de la presentación"),
        ),
        migrations.AddField(
            model_name="invitacion",
            name="foto_cierre",
            field=models.ImageField(blank=True, upload_to="cierres_invitacion/", verbose_name="Foto de cierre"),
        ),
        migrations.AddField(
            model_name="recuerdo",
            name="foto",
            field=models.ImageField(blank=True, upload_to="historia_invitacion/", verbose_name="Foto del recuerdo"),
        ),
    ]
