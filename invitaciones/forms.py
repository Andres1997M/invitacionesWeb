from django import forms

from .models import Confirmacion


class ConfirmacionForm(forms.ModelForm):
    estado = forms.ChoiceField(
        label="¿Nos acompañarás?",
        choices=Confirmacion.Estado.choices,
        widget=forms.RadioSelect,
    )
    cantidad_personas = forms.TypedChoiceField(
        label="¿Cuántas personas asistirán?",
        choices=(),
        coerce=int,
        required=False,
        widget=forms.Select,
    )

    class Meta:
        model = Confirmacion
        fields = ["estado", "cantidad_personas", "comentario"]
        labels = {
            "comentario": "Mensaje (opcional)",
        }
        widgets = {
            "comentario": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, cupo_personas=1, **kwargs):
        self.cupo_personas = max(1, int(cupo_personas))
        super().__init__(*args, **kwargs)
        self.fields["cantidad_personas"].choices = [
            ("", "Selecciona la cantidad"),
            *((cantidad, f"{cantidad} {'persona' if cantidad == 1 else 'personas'}") for cantidad in range(1, self.cupo_personas + 1)),
        ]

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("estado") == Confirmacion.Estado.ASISTIRE:
            cantidad = cleaned_data.get("cantidad_personas")
            if cantidad is None:
                self.add_error("cantidad_personas", "Indica cuántas personas asistirán.")
            elif cantidad > self.cupo_personas:
                self.add_error("cantidad_personas", "La cantidad supera el cupo de esta invitación.")
        else:
            cleaned_data["cantidad_personas"] = 0
        return cleaned_data
