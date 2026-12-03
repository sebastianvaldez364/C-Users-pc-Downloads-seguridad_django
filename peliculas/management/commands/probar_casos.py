"""Ejecuta los 5 casos de la rúbrica contra la aplicación y guarda la tabla
entrada / esperado / observado en evidencias/resultados_pruebas.md."""
from django.conf import settings
from django.core.management.base import BaseCommand
from django.test import Client
from django.urls import reverse


class Command(BaseCommand):
    help = "Corre los casos de prueba (válida, inválida, con/sin coincidencias, escapado)."

    def handle(self, *args, **options):
        c = Client(SERVER_NAME="localhost")
        url = reverse("buscar")

        def get(q):
            r = c.get(url, {"q": q})
            return r.status_code, r.content.decode()

        def n_resultados(html):
            return html.count('class="resultado"')

        filas = []

        # 1. Entrada válida
        q = "faro"
        st, html = get(q)
        ok = st == 200 and "El Faro de Cristal" in html
        filas.append(("1. Entrada válida", q, "HTTP 200, dato aceptado",
                      f"HTTP {st}, {n_resultados(html)} resultado(s)", ok))

        # 2. Entrada inválida (vacío y longitud)
        for etiqueta, q in [("vacío", ""), ("101 caracteres", "a" * 101)]:
            st, html = get(q)
            ok = st == 400 and 'id="errores"' in html
            msg = "mensaje de validación" if 'id="errores"' in html else "sin mensaje"
            filas.append((f"2. Entrada inválida ({etiqueta})", repr(q if len(q) < 20 else q[:10] + "…"),
                          "HTTP 400 + mensaje de validación", f"HTTP {st}, {msg}", ok))

        # 3. Búsqueda con coincidencias (con puntuación legítima)
        for q in ["faro", "O'Brien", "Rock & Roll", "¿Quién"]:
            st, html = get(q)
            ok = st == 200 and n_resultados(html) >= 1
            filas.append(("3. Búsqueda con coincidencias", q, "≥ 1 registro",
                          f"HTTP {st}, {n_resultados(html)} resultado(s)", ok))

        # 4. Búsqueda sin coincidencias (incluye intento de inyección SQL)
        for q in ["zzzxyz", "' OR '1'='1"]:
            st, html = get(q)
            ok = st == 200 and n_resultados(html) == 0 and "No se encontraron coincidencias." in html
            filas.append(("4. Búsqueda sin coincidencias", q, "0 registros + mensaje",
                          f"HTTP {st}, {n_resultados(html)} resultado(s)", ok))

        # 5. Escapado de datos
        q = "<script>alert(1)</script> & <b>"
        st, html = get(q)
        ok = st == 200 and "&lt;script&gt;" in html and "<script>alert(1)" not in html and "&amp;" in html
        filas.append(("5. Escapado de datos", q,
                      "Se ve como texto; en el HTML aparece &lt; &gt; &amp;",
                      "Entidades presentes y sin <script> real" if ok else "FALLÓ el escapado", ok))

        # Salida
        lineas = [
            "# Resultados de pruebas (generado por `python manage.py probar_casos`)",
            "",
            "| Prueba | Entrada | Esperado | Observado | Estado |",
            "|---|---|---|---|---|",
        ]
        for prueba, entrada, esperado, observado, ok in filas:
            entrada_md = entrada.replace("|", "\\|")
            lineas.append(
                f"| {prueba} | `{entrada_md}` | {esperado} | {observado} | {'✅ OK' if ok else '❌ FALLA'} |"
            )
        texto = "\n".join(lineas) + "\n"

        carpeta = settings.BASE_DIR / "evidencias"
        carpeta.mkdir(exist_ok=True)
        (carpeta / "resultados_pruebas.md").write_text(texto, encoding="utf-8")
        self.stdout.write(texto)
        self.stdout.write(f"Guardado en {carpeta / 'resultados_pruebas.md'}")
        if not all(f[4] for f in filas):
            raise SystemExit(1)
