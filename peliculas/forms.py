import re

from django import forms
from django.core.exceptions import ValidationError

# Caracteres de control (incluye NUL, saltos de línea, tabulaciones, etc.).
CARACTERES_DE_CONTROL = re.compile(r"[\x00-\x1f\x7f]")


class BusquedaForm(forms.Form):
    """Reglas de validación de la búsqueda (se aplican siempre en el backend).

    - q: obligatorio, texto, 2 a 100 caracteres, sin espacios sobrantes en los
      extremos y sin caracteres de control.

    Los símbolos como < > & ' " se permiten a propósito: son puntuación legítima
    en títulos (p. ej. "Rock & Roll Express"). No se intenta "filtrar" HTML/SQL
    con listas negras; la defensa real está en la consulta parametrizada y en el
    escapado de salida. La validación solo acota la forma del dato.
    """

    q = forms.CharField(
        label="Título",
        min_length=2,
        max_length=100,
        strip=True,
        required=True,
        error_messages={
            "required": "Escribe un título para buscar.",
            "min_length": "El título debe tener al menos %(limit_value)d caracteres.",
            "max_length": "El título no puede superar los %(limit_value)d caracteres.",
        },
    )

    def clean_q(self):
        valor = self.cleaned_data["q"]
        if CARACTERES_DE_CONTROL.search(valor):
            raise ValidationError(
                "El título contiene caracteres no permitidos (de control).",
                code="caracteres_control",
            )
        return valor
