# Invitaciones virtuales de boda

Aplicación Django para publicar una invitación por enlace, mostrar los datos de la boda y registrar confirmaciones de asistencia.

## Requisitos

- Python 3.10 o superior
- SQLite (incluido con Python)

## Preparación en Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edita `.env` para completar la clave secreta, los dominios autorizados y, si quieres, el nombre o ruta de la base SQLite. No hace falta instalar un servidor de base de datos ni crear las tablas manualmente.

## Crear tablas e iniciar

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Django crea el archivo `db.sqlite3` en la carpeta del proyecto al ejecutar las migraciones. Ese archivo contiene los datos de la aplicación; respáldalo periódicamente. Los archivos de imágenes permanecen en `media/`.

Abre `http://127.0.0.1:8000/gestion/`, inicia sesión y crea una invitación. La ruta del panel se configura con `DJANGO_ADMIN_PATH` en `.env` (por defecto `gestion/`). Agrega los invitados y su cupo de personas en cada fila. Copia y comparte el enlace personalizado que se genera para cada invitado. Sin ese enlace personal, la página de inicio no revela la invitación y la presentación responde como no encontrada.

Para cambiar la contraseña de una cuenta administradora desde PowerShell, activa el entorno virtual y ejecuta `python manage.py changepassword nombre_de_usuario`. Django te pedirá escribirla dos veces sin incluirla en el código del proyecto.

## Personalizar cada invitación

En la ficha de la invitación completa los datos de portada, fecha, lugar, enlace al mapa, protocolo, regalos y fecha límite de confirmación. En **Imágenes de la página de inicio** puedes subir por separado la foto enmarcada y la foto de fondo. La portada de la presentación, la foto de cierre y las fotos de la historia también se suben como archivos. Todas se guardan dentro de `media/` en el proyecto, cada una en su carpeta correspondiente. Debajo de la ficha puedes añadir:

- **Invitados:** registra cada persona o familia, define su cupo y comparte su enlace personal. El RSVP queda asociado a ese registro y solo permite confirmar hasta el cupo indicado.
- **Historia de la pareja:** año, título, descripción y URL de una foto por recuerdo.
- **Cronograma:** hora, título, descripción, emoji opcional y orden de cada momento.
- **Confirmaciones:** quedan guardadas vinculadas a esa invitación y al invitado que respondió; se pueden consultar desde el administrador.

El enlace personal tiene el formato `http://127.0.0.1:8000/?invitado=<código>` en desarrollo. Copia el enlace generado en la ficha del invitado para compartirlo.

Para enviar los avisos por Gmail, configura `EMAIL_HOST_USER` con la cuenta remitente y `EMAIL_HOST_PASSWORD` con una contraseña de aplicación de Google (no la contraseña normal de Gmail). El `.env` ya contiene `EMAIL_HOST=smtp.gmail.com`, puerto `587` y TLS activado. La cuenta debe tener habilitada la verificación en dos pasos para crear una contraseña de aplicación. Completa `DEFAULT_FROM_EMAIL` con el mismo correo remitente y, en cada invitación, **Correo que recibirá las confirmaciones** con el correo destinatario. Sin credenciales SMTP y destinatario configurados, el RSVP se guarda pero no se puede enviar el aviso. [Ayuda oficial de Google sobre contraseñas de aplicación](https://support.google.com/accounts/answer/185833).

La página `/invitacion/<slug>/` presenta esas secciones en tarjetas; se reorganizan en dos columnas para tabletas y una columna para móviles. El QR se genera para la dirección pública de cada invitación. Para cambiar campos en el futuro, modifica los modelos y genera/aplica una migración con `python manage.py makemigrations` y `python manage.py migrate`.

La zona horaria predeterminada es `America/Guayaquil`. Antes de publicar, configura `DJANGO_DEBUG=False`, una clave secreta real y los dominios autorizados.
