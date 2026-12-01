import uuid

from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse


validate_hex_color = RegexValidator(r"^#[0-9A-Fa-f]{6}$", "Usa un color hexadecimal, por ejemplo #39362F.")

FUENTES_PORTADA = [
    ("Georgia, 'Times New Roman', serif", "Serif elegante"),
    ("'Palatino Linotype', 'Book Antiqua', Palatino, serif", "Serif clásica"),
    ("Arial, Helvetica, sans-serif", "Sans serif"),
    ("'Segoe Script', 'Bradley Hand', cursive", "Caligráfica"),
    ("'Courier New', monospace", "Monoespaciada"),
]


class Invitacion(models.Model):
    slug = models.SlugField(max_length=100, unique=True, help_text="Se usa en el enlace público de la invitación.")
    nombre_pareja = models.CharField(max_length=160, verbose_name="Nombres de la pareja", help_text="Texto que aparece en el encabezado. Ejemplo: Ana y Carlos.")
    fecha_boda = models.DateTimeField()
    correo_notificaciones = models.EmailField(blank=True, verbose_name="Correo que recibirá las confirmaciones")
    nombre_salon = models.CharField(max_length=160)
    direccion_salon = models.TextField()
    url_mapa = models.URLField(blank=True, help_text="Enlace de Google Maps u otro mapa")
    nombre_iglesia = models.CharField(max_length=160, blank=True, verbose_name="Iglesia de la ceremonia")
    direccion_iglesia = models.TextField(blank=True, verbose_name="Lugar de la iglesia")
    url_mapa_iglesia = models.URLField(blank=True, verbose_name="Ubicación de la iglesia", help_text="Enlace de Google Maps u otro mapa")
    icono_iglesia = models.ImageField(
        upload_to="iconos_lugares/",
        blank=True,
        verbose_name="Icono de la ceremonia religiosa",
        help_text="Imagen recomendada: 160 × 160 px.",
    )
    icono_recepcion = models.ImageField(
        upload_to="iconos_lugares/",
        blank=True,
        verbose_name="Icono de la recepción",
        help_text="Imagen recomendada: 160 × 160 px.",
    )
    protocolo = models.TextField(blank=True, help_text="Vestimenta, horario de llegada u otras indicaciones")
    informacion_regalos = models.TextField(blank=True)
    datos_cuenta_regalos = models.TextField(blank=True, verbose_name="Datos para depósitos o transferencias")
    qr_regalos = models.ImageField(upload_to="qr_regalos/", blank=True, verbose_name="Código QR para regalos")
    imagen_regalos = models.ImageField(
        upload_to="regalos/",
        blank=True,
        verbose_name="Imagen de la sección de regalos",
        help_text="Se muestra debajo del texto de regalos, antes de la cuenta regresiva.",
    )
    acepta_sobre = models.BooleanField(default=True, verbose_name="También se aceptan regalos en sobre")
    codigo_vestimenta = models.TextField(blank=True, verbose_name="Código de vestimenta")
    vestimenta_ellos = models.TextField(blank=True, verbose_name="Recomendaciones para ellos")
    vestimenta_ellos_evitar = models.TextField(blank=True, verbose_name="Qué evitar para ellos")
    vestimenta_ellas = models.TextField(blank=True, verbose_name="Recomendaciones para ellas")
    vestimenta_ellas_evitar = models.TextField(blank=True, verbose_name="Qué evitar para ellas")
    mensaje = models.TextField(blank=True)
    color_mensaje_portada = models.CharField(
        max_length=7,
        default="#542A37",
        validators=[validate_hex_color],
        verbose_name="Color del mensaje de portada",
    )
    color_nombres_portada = models.CharField(
        max_length=7,
        default="#542A37",
        validators=[validate_hex_color],
        verbose_name="Color de los nombres de la pareja",
    )
    fuente_nombres_portada = models.CharField(
        max_length=100,
        choices=FUENTES_PORTADA,
        default="Georgia, 'Times New Roman', serif",
        verbose_name="Tipo de letra de los nombres",
    )
    fuente_mensaje_portada = models.CharField(
        max_length=100,
        choices=FUENTES_PORTADA,
        default="'Segoe Script', 'Bradley Hand', cursive",
        verbose_name="Tipo de letra del mensaje",
    )
    tamano_mensaje_portada = models.PositiveSmallIntegerField(
        default=34,
        validators=[MinValueValidator(16), MaxValueValidator(60)],
        verbose_name="Tamaño del mensaje de portada",
        help_text="Tamaño en píxeles; elige un valor entre 16 y 60.",
    )
    fecha_limite_rsvp = models.DateField(
        null=True,
        blank=True,
        verbose_name="Fecha de cierre de confirmaciones",
        help_text="Desde esta fecha inclusive ya no se aceptarán respuestas.",
    )
    foto_inicio = models.ImageField(
        upload_to="inicio_invitacion/",
        blank=True,
        verbose_name="Foto principal de inicio",
        help_text="Fotografía enmarcada que aparece en la página inicial",
    )
    foto_fondo = models.ImageField(
        upload_to="fondos_invitacion/",
        blank=True,
        verbose_name="Foto de fondo de inicio",
        help_text="Imagen de fondo de la página de inicio",
    )
    foto_portada = models.ImageField(
        upload_to="portadas_invitacion/",
        blank=True,
        verbose_name="Foto de portada de la presentación",
    )
    foto_cierre = models.ImageField(
        upload_to="cierres_invitacion/",
        blank=True,
        verbose_name="Foto de cierre",
    )
    foto_pareja_vestimenta = models.ImageField(
        upload_to="pareja_vestimenta/",
        blank=True,
        verbose_name="Imagen central de la pareja para vestimenta",
        help_text="Imagen vertical de la pareja con los atuendos sugeridos.",
    )
    fondo_detalles = models.ImageField(upload_to="fondos_paginas/", blank=True, verbose_name="Fondo de la página de detalles")
    fondo_itinerario = models.ImageField(upload_to="fondos_paginas/", blank=True, verbose_name="Fondo de la página del itinerario")
    fondo_regalos = models.ImageField(upload_to="fondos_paginas/", blank=True, verbose_name="Fondo de la página de regalos")
    fondo_vestimenta = models.ImageField(upload_to="fondos_paginas/", blank=True, verbose_name="Fondo de la página de vestimenta")
    fondo_confirmacion = models.ImageField(upload_to="fondos_paginas/", blank=True, verbose_name="Fondo de la página de confirmación")
    fondo_gracias = models.ImageField(upload_to="fondos_paginas/", blank=True, verbose_name="Fondo de agradecimiento por confirmar")
    cancion_fondo = models.FileField(
        upload_to="musica_invitacion/",
        blank=True,
        verbose_name="Canción de fondo",
        help_text="Sube un archivo MP3 para reproducirlo durante la invitación.",
    )
    frase_cierre = models.CharField(max_length=200, blank=True, default="Con cariño")
    color_titulos = models.CharField(max_length=7, default="#39362F", validators=[validate_hex_color], verbose_name="Títulos")
    color_texto = models.CharField(max_length=7, default="#79756B", validators=[validate_hex_color], verbose_name="Texto")
    color_acento = models.CharField(max_length=7, default="#828875", validators=[validate_hex_color], verbose_name="Acentos")
    color_botones = models.CharField(max_length=7, default="#71806D", validators=[validate_hex_color], verbose_name="Botones")
    activa = models.BooleanField(default=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_boda"]
        verbose_name = "invitación"
        verbose_name_plural = "invitaciones"
        db_table = "invitaciones_invitacion"

    def __str__(self):
        return f"{self.nombre_pareja} — {self.fecha_boda:%d/%m/%Y}"

    def get_absolute_url(self):
        return reverse("invitacion_publica", kwargs={"slug": self.slug})


class ColorEvitar(models.Model):
    invitacion = models.ForeignKey(Invitacion, on_delete=models.CASCADE, related_name="colores_evitar")
    nombre = models.CharField(max_length=80, verbose_name="Nombre del color", help_text="Ejemplo: Blanco")
    color = models.CharField(max_length=7, default="#FFFFFF", validators=[validate_hex_color], verbose_name="Muestra de color")
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name = "color a evitar"
        verbose_name_plural = "colores a evitar"
        db_table = "invitaciones_colorevitar"

    def __str__(self):
        return self.nombre


class EjemploVestimenta(models.Model):
    invitacion = models.ForeignKey(Invitacion, on_delete=models.CASCADE, related_name="ejemplos_vestimenta")
    imagen = models.ImageField(upload_to="ejemplos_vestimenta/", verbose_name="Imagen del atuendo")
    descripcion = models.CharField(max_length=120, blank=True, verbose_name="Descripción")
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["orden", "pk"]
        verbose_name = "ejemplo de vestimenta"
        verbose_name_plural = "ejemplos de vestimenta"
        db_table = "invitaciones_ejemplovestimenta"

    def __str__(self):
        return self.descripcion or f"Ejemplo de atuendo {self.orden + 1}"


class Invitado(models.Model):
    invitacion = models.ForeignKey(Invitacion, on_delete=models.CASCADE, related_name="invitados")
    nombre = models.CharField(max_length=180, help_text="Ejemplo: Agustín Maza y familia")
    cupo_personas = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1)], verbose_name="Cupo de personas", help_text="Cantidad máxima de asistentes autorizados para este enlace.")
    codigo = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    activo = models.BooleanField(default=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "invitado"
        verbose_name_plural = "invitados"
        db_table = "invitaciones_invitado"

    def __str__(self):
        return self.nombre

    def get_absolute_url(self):
        return f"{reverse('inicio')}?invitado={self.codigo}"


class Recuerdo(models.Model):
    invitacion = models.ForeignKey(Invitacion, on_delete=models.CASCADE, related_name="recuerdos")
    anio = models.PositiveSmallIntegerField()
    titulo = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    foto = models.ImageField(upload_to="historia_invitacion/", blank=True, verbose_name="Foto del recuerdo")
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["orden", "anio"]
        verbose_name = "recuerdo de la historia"
        verbose_name_plural = "historia de la pareja"
        db_table = "invitaciones_recuerdo"

    def __str__(self):
        return f"{self.anio} — {self.titulo}"


class Momento(models.Model):
    invitacion = models.ForeignKey(Invitacion, on_delete=models.CASCADE, related_name="momentos")
    hora = models.TimeField()
    titulo = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=200, blank=True)
    icono = models.CharField(max_length=8, blank=True, help_text="Emoji opcional, por ejemplo 💍")
    icono_imagen = models.ImageField(
        upload_to="iconos_cronograma/",
        blank=True,
        verbose_name="Imagen del momento",
        help_text="Imagen cuadrada recomendada; se ajustará al tamaño del cronograma.",
    )
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["orden", "hora"]
        verbose_name = "momento del cronograma"
        verbose_name_plural = "cronograma"
        db_table = "invitaciones_momento"

    def __str__(self):
        return f"{self.hora:%H:%M} — {self.titulo}"


class Confirmacion(models.Model):
    class Estado(models.TextChoices):
        ASISTIRE = "asistire", "Sí, asistiré"
        NO_ASISTIRE = "no_asistire", "No podré asistir"

    invitacion = models.ForeignKey(Invitacion, on_delete=models.CASCADE, related_name="confirmaciones")
    invitado = models.ForeignKey(Invitado, on_delete=models.SET_NULL, null=True, blank=True, related_name="confirmaciones")
    codigo = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    nombre_invitado = models.CharField(max_length=160)
    correo = models.EmailField(blank=True)
    estado = models.CharField(max_length=20, choices=Estado.choices)
    cantidad_personas = models.PositiveSmallIntegerField(default=1)
    comentario = models.TextField(blank=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creada"]
        verbose_name = "confirmación"
        verbose_name_plural = "confirmaciones"
        db_table = "invitaciones_confirmacion"
        constraints = [
            models.UniqueConstraint(fields=["invitado"], condition=models.Q(invitado__isnull=False), name="confirmacion_unica_por_invitado"),
        ]

    def __str__(self):
        return f"{self.nombre_invitado}: {self.get_estado_display()}"
