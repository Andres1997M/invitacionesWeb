from io import BytesIO

from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpResponse
from django import forms
from django.shortcuts import redirect, render
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.text import slugify
from zipfile import BadZipFile

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils.exceptions import InvalidFileException

from .models import ColorEvitar, Confirmacion, EjemploVestimenta, Invitacion, Invitado, Momento, Recuerdo


class ConfirmacionInline(admin.TabularInline):
    model = Confirmacion
    extra = 0
    readonly_fields = ("codigo", "creada")


class RecuerdoInline(admin.StackedInline):
    model = Recuerdo
    extra = 0
    ordering = ("orden", "anio")


class MomentoInline(admin.TabularInline):
    model = Momento
    extra = 0
    fields = ("hora", "titulo", "descripcion", "icono_imagen", "icono", "orden")
    ordering = ("orden", "hora")


class InvitadoInline(admin.TabularInline):
    model = Invitado
    extra = 0
    fields = ("nombre", "cupo_personas", "activo", "codigo", "enlace_publico")
    readonly_fields = ("codigo", "enlace_publico")

    @admin.display(description="Enlace personalizado")
    def enlace_publico(self, obj):
        if not obj or not obj.pk:
            return "Guarda el invitado para generar su enlace"
        return format_html('<a href="{}" target="_blank" rel="noopener">Abrir invitación</a>', obj.get_absolute_url())


class ColorEvitarInline(admin.TabularInline):
    class Form(forms.ModelForm):
        class Meta:
            model = ColorEvitar
            fields = "__all__"
            widgets = {"color": forms.TextInput(attrs={"type": "color"})}

    model = ColorEvitar
    form = Form
    extra = 0
    fields = ("nombre", "color", "orden")
    ordering = ("orden", "nombre")


class EjemploVestimentaInline(admin.StackedInline):
    model = EjemploVestimenta
    extra = 0
    fields = ("imagen", "descripcion", "orden")
    ordering = ("orden",)


@admin.register(Invitacion)
class InvitacionAdmin(admin.ModelAdmin):
    class Form(forms.ModelForm):
        class Meta:
            model = Invitacion
            fields = "__all__"
            widgets = {name: forms.TextInput(attrs={"type": "color"}) for name in ("color_titulos", "color_texto", "color_acento", "color_botones", "color_mensaje_portada", "color_nombres_portada")}

    form = Form
    list_display = ("nombre_pareja", "fecha_boda", "nombre_salon", "activa")
    list_filter = ("activa", "fecha_boda")
    prepopulated_fields = {"slug": ("nombre_pareja",)}
    fieldsets = (
        ("Imágenes de la invitación", {"fields": ("foto_inicio", "foto_fondo", "foto_portada")}),
        ("Fondos de las páginas internas", {"fields": ("fondo_detalles", "fondo_itinerario", "fondo_regalos", "fondo_vestimenta", "fondo_confirmacion", "fondo_gracias")} ),
        ("Música de la invitación", {"fields": ("cancion_fondo",)}),
        ("Portada de la presentación y fecha", {"fields": ("slug", "fecha_boda", "correo_notificaciones", "activa")}),
        ("Nombres de la pareja", {"fields": ("nombre_pareja", "color_nombres_portada", "fuente_nombres_portada")}),
        ("Mensaje de portada", {"fields": ("mensaje", "color_mensaje_portada", "tamano_mensaje_portada", "fuente_mensaje_portada")}),
        ("Lugar y detalles", {"fields": ("nombre_iglesia", "direccion_iglesia", "url_mapa_iglesia", "nombre_salon", "direccion_salon", "url_mapa")} ),
        ("Iconos de ceremonia y recepción", {"fields": ("icono_iglesia", "icono_recepcion")} ),
        ("Regalos", {"fields": ("informacion_regalos", "datos_cuenta_regalos", "qr_regalos", "imagen_regalos")} ),
        ("Cierre de confirmaciones", {"fields": ("fecha_limite_rsvp",)}),
        ("Colores de la invitación", {"fields": ("color_titulos", "color_texto", "color_acento", "color_botones")} ),
    )
    inlines = [InvitadoInline, RecuerdoInline, MomentoInline, EjemploVestimentaInline, ColorEvitarInline, ConfirmacionInline]


@admin.register(Invitado)
class InvitadoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "invitacion", "cupo_personas", "activo", "enlace_publico")
    list_filter = ("activo", "invitacion")
    search_fields = ("nombre", "invitacion__nombre_pareja")
    readonly_fields = ("codigo", "creada", "enlace_publico")

    class ImportExcelForm(forms.Form):
        invitacion = forms.ModelChoiceField(
            queryset=Invitacion.objects.order_by("nombre_pareja"),
            label="Invitación",
            help_text="Los invitados del archivo se agregarán a esta invitación.",
        )
        archivo = forms.FileField(
            label="Archivo Excel (.xlsx)",
            help_text="La primera fila debe contener las columnas nombre y cupoPersonas.",
        )

        def clean_archivo(self):
            archivo = self.cleaned_data["archivo"]
            if not archivo.name.lower().endswith(".xlsx"):
                raise forms.ValidationError("Selecciona un archivo de Excel con formato .xlsx.")
            if archivo.size > 10 * 1024 * 1024:
                raise forms.ValidationError("El archivo no puede superar los 10 MB.")
            return archivo

    class DeleteAllForm(forms.Form):
        invitacion = forms.ModelChoiceField(
            queryset=Invitacion.objects.order_by("nombre_pareja"),
            required=False,
            empty_label="Todas las invitaciones",
            label="Alcance del borrado",
        )
        confirmar = forms.BooleanField(
            required=True,
            label="Confirmo que deseo borrar los invitados del alcance seleccionado.",
        )

    def get_urls(self):
        custom_urls = [
            path("importar-excel/", self.admin_site.admin_view(self.importar_excel), name="invitaciones_invitado_importar_excel"),
            path("exportar-excel/", self.admin_site.admin_view(self.exportar_excel), name="invitaciones_invitado_exportar_excel"),
            path("plantilla-excel/", self.admin_site.admin_view(self.plantilla_excel), name="invitaciones_invitado_plantilla_excel"),
            path("borrar-todos/", self.admin_site.admin_view(self.borrar_todos), name="invitaciones_invitado_borrar_todos"),
        ]
        return custom_urls + super().get_urls()

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["import_excel_url"] = reverse("admin:invitaciones_invitado_importar_excel")
        extra_context["export_excel_url"] = reverse("admin:invitaciones_invitado_exportar_excel")
        extra_context["delete_all_url"] = reverse("admin:invitaciones_invitado_borrar_todos")
        return super().changelist_view(request, extra_context=extra_context)

    def importar_excel(self, request):
        if not self.has_add_permission(request):
            raise PermissionDenied

        errors = []
        form = self.ImportExcelForm(request.POST or None, request.FILES or None)
        if request.method == "POST" and form.is_valid():
            try:
                workbook = load_workbook(form.cleaned_data["archivo"], read_only=True, data_only=True)
                sheet = workbook.active
                rows = sheet.iter_rows(values_only=True)
                header = next(rows, None)
                normalized_header = [str(value or "").strip().lower() for value in (header or ())]
                if "nombre" not in normalized_header or "cupopersonas" not in normalized_header:
                    errors.append("El Excel debe incluir los encabezados nombre y cupoPersonas en la primera fila.")
                else:
                    name_column = normalized_header.index("nombre")
                    capacity_column = normalized_header.index("cupopersonas")
                    pending = []
                    for row_number, row in enumerate(rows, start=2):
                        if row_number > 5001:
                            errors.append("El archivo supera el máximo de 5.000 invitados.")
                            break
                        name = row[name_column] if name_column < len(row) else None
                        capacity = row[capacity_column] if capacity_column < len(row) else None
                        if name is None and capacity is None:
                            continue
                        name = str(name).strip() if name is not None else ""
                        if not name:
                            errors.append(f"Fila {row_number}: falta el nombre del invitado.")
                            continue
                        if len(name) > 180:
                            errors.append(f"Fila {row_number}: el nombre no puede superar 180 caracteres.")
                            continue
                        try:
                            if isinstance(capacity, bool):
                                raise ValueError
                            if isinstance(capacity, float) and capacity.is_integer():
                                numeric_capacity = int(capacity)
                            else:
                                numeric_capacity = int(str(capacity).strip())
                            if numeric_capacity < 1 or numeric_capacity > 32767:
                                raise ValueError
                        except (TypeError, ValueError):
                            errors.append(f"Fila {row_number}: cupoPersonas debe ser un entero entre 1 y 32767.")
                            continue
                        pending.append(Invitado(invitacion=form.cleaned_data["invitacion"], nombre=name, cupo_personas=numeric_capacity))
                    if not pending and not errors:
                        errors.append("El archivo no contiene filas de invitados para importar.")
                    if not errors:
                        with transaction.atomic():
                            previous_count = Invitado.objects.filter(invitacion=form.cleaned_data["invitacion"]).count()
                            Invitado.objects.filter(invitacion=form.cleaned_data["invitacion"]).delete()
                            Invitado.objects.bulk_create(pending)
                        messages.success(request, f"Se reemplazaron {previous_count} invitados por {len(pending)} invitados del archivo.")
                        return redirect(reverse("admin:invitaciones_invitado_changelist") + f"?invitacion__id__exact={form.cleaned_data['invitacion'].pk}")
                workbook.close()
            except (OSError, ValueError, KeyError, StopIteration, BadZipFile, InvalidFileException) as exc:
                errors.append(f"No se pudo leer el archivo Excel. Revisa que sea un archivo .xlsx válido. ({exc})")

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": "Importar invitados desde Excel",
            "form": form,
            "errors": errors,
            "template_url": reverse("admin:invitaciones_invitado_plantilla_excel"),
        }
        return render(request, "admin/invitaciones/invitado/import_excel.html", context)

    def borrar_todos(self, request):
        if not self.has_delete_permission(request):
            raise PermissionDenied

        form = self.DeleteAllForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            invitacion = form.cleaned_data["invitacion"]
            queryset = Invitado.objects.all()
            if invitacion:
                queryset = queryset.filter(invitacion=invitacion)
            with transaction.atomic():
                deleted_count, _ = queryset.delete()
            scope = invitacion.nombre_pareja if invitacion else "todas las invitaciones"
            messages.success(request, f"Se eliminaron {deleted_count} invitados de {scope}.")
            if invitacion:
                return redirect(reverse("admin:invitaciones_invitado_changelist") + f"?invitacion__id__exact={invitacion.pk}")
            return redirect("admin:invitaciones_invitado_changelist")

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": "Borrar invitados",
            "form": form,
        }
        return render(request, "admin/invitaciones/invitado/delete_all.html", context)

    def exportar_excel(self, request):
        if not self.has_view_permission(request):
            raise PermissionDenied
        changelist = self.get_changelist_instance(request)
        invitados = changelist.get_queryset(request).select_related("invitacion").order_by("invitacion__nombre_pareja", "nombre")
        invitation_id = request.GET.get("invitacion__id__exact")

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Invitados"
        sheet.append(("nombre", "cupoPersonas", "enlace"))
        for invitado in invitados:
            link = request.build_absolute_uri(invitado.get_absolute_url())
            sheet.append((invitado.nombre, invitado.cupo_personas, link))
            # Force user supplied names and URLs to remain plain text in Excel.
            sheet.cell(sheet.max_row, 1).data_type = "s"
            sheet.cell(sheet.max_row, 3).data_type = "s"
        sheet.column_dimensions["A"].width = 34
        sheet.column_dimensions["B"].width = 16
        sheet.column_dimensions["C"].width = 72

        output = BytesIO()
        workbook.save(output)
        filename = "invitados.xlsx"
        if invitation_id:
            invitacion = Invitacion.objects.filter(pk=invitation_id).first()
            if invitacion:
                filename = f"invitados-{slugify(invitacion.nombre_pareja) or invitacion.pk}.xlsx"
        response = HttpResponse(output.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    def plantilla_excel(self, request):
        if not self.has_view_permission(request):
            raise PermissionDenied
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Invitados"
        sheet.append(("nombre", "cupoPersonas"))
        sheet.append(("Ejemplo: Familia Pérez", 3))
        sheet.column_dimensions["A"].width = 34
        sheet.column_dimensions["B"].width = 18
        output = BytesIO()
        workbook.save(output)
        response = HttpResponse(output.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = 'attachment; filename="plantilla-invitados.xlsx"'
        return response

    @admin.display(description="Enlace personalizado")
    def enlace_publico(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener">{}</a>', obj.get_absolute_url(), obj.get_absolute_url())


@admin.register(Confirmacion)
class ConfirmacionAdmin(admin.ModelAdmin):
    list_display = ("nombre_invitado", "invitacion", "estado", "cantidad_personas", "creada")
    list_filter = ("estado", "invitacion")
    search_fields = ("nombre_invitado", "correo")
    readonly_fields = ("codigo", "creada")

    def get_urls(self):
        custom_urls = [
            path(
                "reporte-asistentes.xlsx",
                self.admin_site.admin_view(self.reporte_asistentes),
                name="invitaciones_confirmacion_reporte_asistentes",
            ),
        ]
        return custom_urls + super().get_urls()

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["attendance_report_url"] = reverse("admin:invitaciones_confirmacion_reporte_asistentes")
        return super().changelist_view(request, extra_context=extra_context)

    def reporte_asistentes(self, request):
        if not self.has_view_permission(request):
            raise PermissionDenied

        confirmaciones = self.get_queryset(request).filter(
            estado=Confirmacion.Estado.ASISTIRE
        ).select_related("invitacion").order_by("invitacion__nombre_pareja", "nombre_invitado")
        invitation_id = request.GET.get("invitacion__id__exact")
        if invitation_id:
            confirmaciones = confirmaciones.filter(invitacion_id=invitation_id)

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Asistentes confirmados"
        sheet.append(("Invitación", "Nombre del invitado", "Personas confirmadas"))

        total_personas = 0
        total_respuestas = 0
        for confirmacion in confirmaciones:
            sheet.append((
                confirmacion.invitacion.nombre_pareja,
                confirmacion.nombre_invitado,
                confirmacion.cantidad_personas,
            ))
            sheet.cell(sheet.max_row, 1).data_type = "s"
            sheet.cell(sheet.max_row, 2).data_type = "s"
            total_personas += confirmacion.cantidad_personas
            total_respuestas += 1

        sheet.append(("", "TOTAL DE PERSONAS", total_personas))
        sheet.append(("INVITADOS QUE CONFIRMARON", total_respuestas, ""))
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="542A37")
        for row in sheet.iter_rows(min_row=sheet.max_row - 1, max_row=sheet.max_row):
            for cell in row:
                cell.font = Font(bold=True)
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = f"A1:C{max(1, sheet.max_row - 2)}"
        for column, width in {"A": 32, "B": 36, "C": 25}.items():
            sheet.column_dimensions[column].width = width

        output = BytesIO()
        workbook.save(output)
        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="reporte-asistentes-confirmados.xlsx"'
        return response
