import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("invitaciones", "0002_invitation_story_and_program")]

    operations = [
        migrations.CreateModel(
            name="Invitado",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nombre", models.CharField(help_text="Ejemplo: Agustín Maza y familia", max_length=180)),
                ("codigo", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("activo", models.BooleanField(default=True)),
                ("creada", models.DateTimeField(auto_now_add=True)),
                ("invitacion", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="invitados", to="invitaciones.invitacion")),
            ],
            options={
                "db_table": "invitaciones_invitado",
                "ordering": ["nombre"],
                "verbose_name": "invitado",
                "verbose_name_plural": "invitados",
            },
        ),
    ]
