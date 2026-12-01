from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("invitaciones", "0003_invitado")]

    operations = [
        migrations.AddField(
            model_name="invitacion",
            name="foto_fondo",
            field=models.ImageField(
                blank=True,
                help_text="Imagen de fondo de la página de inicio",
                upload_to="fondos_invitacion/",
            ),
        ),
    ]
