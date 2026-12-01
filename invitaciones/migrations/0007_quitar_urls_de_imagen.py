from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("invitaciones", "0006_archivos_de_imagenes")]

    operations = [
        migrations.RemoveField(model_name="invitacion", name="foto_portada_url"),
        migrations.RemoveField(model_name="invitacion", name="foto_cierre_url"),
        migrations.RemoveField(model_name="recuerdo", name="foto_url"),
    ]
