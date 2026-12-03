from django.shortcuts import render

from .consultas import buscar_orm
from .forms import BusquedaForm


def buscar(request):
    contexto = {
        "valor_q": request.GET.get("q", ""),
        "termino": None,
        "resultados": None,
    }
    status = 200

    if "q" in request.GET:
        form = BusquedaForm(request.GET)  # 1) validación en el backend
        if form.is_valid():
            termino = form.cleaned_data["q"]
            contexto["termino"] = termino
            contexto["resultados"] = list(buscar_orm(termino))  # 2) consulta parametrizada
        else:
            status = 400
    else:
        form = BusquedaForm()

    contexto["form"] = form
    # 3) La plantilla muestra el término con autoescape (ver buscar.html).
    return render(request, "peliculas/buscar.html", contexto, status=status)
