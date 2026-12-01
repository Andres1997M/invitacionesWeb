from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("invitaciones", "0004_foto_fondo")]

    operations = [
        migrations.AddField(
            model_name="invitacion",
            name="foto_inicio",
            field=models.ImageField(
                blank=True,
                help_text="Fotografía enmarcada que aparece en la página inicial",
                upload_to="inicio_invitacion/",
                verbose_name="Foto principal de inicio",
            ),
        ),
    ]
