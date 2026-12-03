# Laboratorio de seguridad web: SQL Injection y XSS en Django

Catálogo de películas ficticio con una búsqueda por título que demuestra tres medidas de prevención:
**validación de entradas**, **consultas parametrizadas** y **escapado de datos en HTML**.

- Autor: Sebastián
- Stack: Python 3 + Django 5.2+ + SQLite

---

## 1. Instalación y ejecución

Desde la carpeta del proyecto (la que contiene `manage.py`):

```bash
# 1) Entorno virtual
python -m venv venv
# Windows (PowerShell):  .\venv\Scripts\Activate.ps1
# Windows (cmd):         venv\Scripts\activate.bat
# Linux / macOS:         source venv/bin/activate

# 2) Dependencias
pip install -r requirements.txt

# 3) Base de datos (crea db.sqlite3 con la tabla de películas)
python manage.py migrate

# 4) Datos de prueba (10 películas ficticias; se puede repetir sin duplicar)
python manage.py cargar_datos

# 5) Servidor
python manage.py runserver
```

Abre <http://127.0.0.1:8000/>.

> Si PowerShell bloquea la activación del entorno: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

### Reproducir las pruebas

```bash
python manage.py test -v 2          # pruebas automáticas (unittest de Django)
python manage.py probar_casos       # corre los 5 casos y genera evidencias/resultados_pruebas.md
```

`probar_casos` escribe la tabla **entrada / esperado / observado** en `evidencias/resultados_pruebas.md`.
Las capturas de pantalla se toman manualmente en el navegador (sección 5) y se guardan en `capturas/`.

### Datos de prueba

| Título | Para qué sirve |
|---|---|
| El Faro de Cristal | búsqueda simple (`faro`) |
| O'Brien: Regreso a casa | puntuación legítima: apóstrofo y dos puntos |
| Rock & Roll Express | puntuación legítima: `&` |
| ¿Quién robó la luna? | puntuación legítima: signos y acentos del español |
| Código 404, Sombras en el Desierto, La Receta Secreta, Noche de Neón, Mapa del Tesoro Perdido, Órbita 9 | relleno del catálogo |

Una búsqueda como `zzzxyz` es válida pero no existe: debe devolver el resultado vacío.

---

## 2. Investigación de las vulnerabilidades

### 2.1 Inyección SQL

| Punto | Descripción |
|---|---|
| **Por dónde entra el dato** | El parámetro `q` del formulario de búsqueda (`GET /?q=...`). |
| **Quién lo procesa y dónde surge el riesgo** | La capa que arma la consulta SQL. El riesgo aparece cuando el texto del usuario se **concatena o formatea dentro** de la instrucción (por ejemplo con `f"... LIKE '%{q}%'"`). Entonces el motor no distingue entre el código SQL del programador y el texto del usuario: una comilla `'` cierra el literal y lo que sigue se ejecuta como SQL. |
| **Consecuencia posible** | Leer datos que no corresponden (con `' OR '1'='1` la condición siempre es verdadera y devuelve todo el catálogo), extraer otras tablas con `UNION SELECT`, modificar o borrar datos, o saltarse un login. Afecta la confidencialidad, integridad y disponibilidad de la base. |
| **Prevención y cómo verificarla** | **Consulta parametrizada**: la instrucción SQL lleva un marcador (`%s`/`?`) y el valor viaja aparte, de modo que siempre se trata como dato. Complemento: validación de forma (longitud, caracteres de control). Verificación: buscar `' OR '1'='1` debe devolver **0 resultados** y no el catálogo completo; `'; DROP TABLE ...; --` no debe borrar nada (la tabla sigue con 10 filas). |

**Recorrido del dato (SQL Injection):**

```
VULNERABLE
  Navegador ──q="' OR '1'='1"──► vista ──► SQL armado por concatenación
                                           SELECT ... WHERE titulo LIKE '%' OR '1'='1%'
                                                          └─ el dato pasó a ser CÓDIGO ──► BD devuelve TODO

PROTEGIDO (este proyecto)
  Navegador ──q="' OR '1'='1"──► BusquedaForm (valida forma)
                                   └► consulta parametrizada
                                        SQL:      ... WHERE titulo LIKE %s ESCAPE '\'
                                        Parámetro: ["%' OR '1'='1%"]   ← viaja aparte, es solo texto
                                      ──► BD busca ese texto literal ──► 0 resultados
```

### 2.2 Cross-Site Scripting (XSS)

| Punto | Descripción |
|---|---|
| **Por dónde entra el dato** | También el parámetro `q`: se reutiliza para mostrar «Resultados para: …» y para rellenar el campo de texto. |
| **Quién lo procesa y dónde surge el riesgo** | El motor de plantillas, al construir la página HTML. El riesgo aparece si el texto del usuario se inserta **sin escapar**: el navegador interpreta `<script>` o un atributo con comillas como código HTML/JS de la página, no como texto. |
| **Consecuencia posible** | Ejecutar JavaScript en el navegador de la víctima (por ejemplo, si abre un enlace manipulado `/?q=<script>…</script>`): robo de datos de sesión, acciones en su nombre, redirecciones a sitios falsos o modificación de la página que ve. |
| **Prevención y cómo verificarla** | **Escapado de salida**: convertir `<`, `>`, `&`, `'` y `"` en entidades HTML (`&lt;`, `&gt;`, `&amp;`, `&#x27;`, `&quot;`) para que se muestren como texto. Django lo hace con *autoescape* en `{{ variable }}`. Verificación: buscar `<script>alert(1)</script>` debe mostrarse tal cual en pantalla, sin ventana de alerta, y en el inspector (Elements) el HTML debe contener `&lt;script&gt;`. |

**Recorrido del dato (XSS reflejado):**

```
VULNERABLE (|safe o autoescape off)
  Navegador ──q="<script>alert(1)</script>"──► vista ──► plantilla inserta el texto SIN escapar
        ◄── <p>Resultados para: <script>alert(1)</script></p> ── el navegador EJECUTA el script

PROTEGIDO (este proyecto)
  Navegador ──q="<script>alert(1)</script>"──► BusquedaForm (valida) ──► vista ──► plantilla con {{ termino }}
        ◄── <p>Resultados para: &lt;script&gt;alert(1)&lt;/script&gt;</p> ── el navegador lo muestra como TEXTO
```

### 2.3 Fuentes consultadas

1. Django Software Foundation. *Security in Django* (protección contra XSS e inyección SQL). <https://docs.djangoproject.com/en/5.2/topics/security/>
2. Django Software Foundation. *Form and field validation*. <https://docs.djangoproject.com/en/5.2/ref/forms/validation/>
3. OWASP Cheat Sheet Series. *SQL Injection Prevention Cheat Sheet* (Primary Defenses, Parameterized Queries). <https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html>

---

## 3. Medidas implementadas y dónde está cada una

### 3.1 Validación de entradas (backend)

Reglas del campo `q`:

| Regla | Valor |
|---|---|
| Obligatorio | Sí (vacío o solo espacios se rechaza) |
| Tipo | Texto |
| Longitud | Mínimo 2, máximo 100 caracteres |
| Formato | Se recortan espacios en los extremos; se rechazan caracteres de control (saltos de línea, NUL, etc.) |
| Símbolos `< > & ' "` | **Permitidos** (son puntuación legítima, p. ej. «Rock & Roll Express»); su seguridad la garantizan las otras dos medidas |

Ubicación:

- `peliculas/forms.py` líneas 22-33: campo `q` con `required`, `min_length=2`, `max_length=100`, `strip=True` y mensajes de error en español.
- `peliculas/forms.py` líneas 35-42: `clean_q()` rechaza caracteres de control.
- `peliculas/views.py` líneas 16-17: la vista instancia `BusquedaForm(request.GET)` y solo consulta si `is_valid()`; si no, responde **HTTP 400** con el mensaje.
- `peliculas/templates/peliculas/buscar.html` línea 20: el formulario usa `novalidate` y el input no lleva `maxlength`/`required`, para que el rechazo lo haga el backend y no el navegador.

### 3.2 Consulta parametrizada

La consulta que recibe el valor del usuario está en `peliculas/consultas.py`:

```python
# consultas.py, línea 15 — variante ORM (la que usa la vista)
return Pelicula.objects.filter(titulo__icontains=termino)

# consultas.py, líneas 31-37 — variante con SQL explícito, valor como parámetro separado
patron = f"%{_escapar_comodines_like(termino)}%"
sql = (
    f"SELECT * FROM {Pelicula._meta.db_table} "
    "WHERE titulo LIKE %s ESCAPE '\\' "
    "ORDER BY titulo"
)
return list(Pelicula.objects.raw(sql, [patron]))   # ← línea 37: el valor va en la lista de parámetros
```

- La instrucción SQL contiene solo el marcador `%s`; el valor del usuario **nunca** se concatena.
- `peliculas/views.py` línea 20 llama a `buscar_orm(termino)`.
- Los comodines `%` y `_` de `LIKE` se escapan para buscarlos como texto literal.
- Hay pruebas que comprueban que ambas variantes dan el mismo resultado y que los payloads de inyección no devuelven filas (`PruebaConsultaParametrizada`, `PruebaBusquedaSinCoincidencias`).

### 3.3 Escapado de datos en HTML

Punto de la plantilla donde se muestra el dato: `peliculas/templates/peliculas/buscar.html`

- Línea 35: `<p id="termino-consultado">Resultados para: <strong>{{ termino }}</strong></p>`
- Línea 22: `value="{{ valor_q }}"` (el término también regresa dentro de un atributo; las comillas se escapan como `&quot;`).

Django aplica *autoescape* a `{{ ... }}` por defecto. No se usa `|safe` ni `{% autoescape off %}` con datos del usuario.

---

## 4. Pruebas (entrada → esperado → observado)

Los casos de la rúbrica están automatizados en `peliculas/tests.py` y en `python manage.py probar_casos`.
La columna «Observado» la genera `probar_casos` en `evidencias/resultados_pruebas.md` al ejecutarlo en tu equipo.

| # | Prueba | Entrada | Esperado | Captura |
|---|---|---|---|---|
| 1 | Entrada válida | `faro` | HTTP 200; aparece «El Faro de Cristal» | `capturas/01_entrada_valida.png` |
| 2a | Entrada inválida (vacío) | `` (vacío) | HTTP 400; mensaje «Escribe un título para buscar.» | `capturas/02a_invalida_vacio.png` |
| 2b | Entrada inválida (longitud) | 101 caracteres | HTTP 400; mensaje «no puede superar los 100 caracteres» | `capturas/02b_invalida_longitud.png` |
| 3 | Búsqueda con coincidencias | `O'Brien`, `Rock & Roll`, `¿Quién` | Devuelve la(s) película(s) correspondiente(s) | `capturas/03_con_coincidencias.png` |
| 4a | Búsqueda sin coincidencias | `zzzxyz` | Mensaje «No se encontraron coincidencias.» | `capturas/04a_sin_coincidencias.png` |
| 4b | Intento de inyección SQL | `' OR '1'='1` | 0 resultados (no devuelve todo el catálogo) | `capturas/04b_sqli_sin_efecto.png` |
| 5 | Escapado de datos | `<script>alert(1)</script> & <b>` | Se ve como texto; sin alerta; el inspector muestra `&lt;script&gt;` | `capturas/05_escapado.png` y `capturas/05b_inspector.png` |

### Cómo tomar las capturas

1. `python manage.py runserver` y abrir <http://127.0.0.1:8000/>.
2. Escribir cada entrada de la tabla en el formulario y capturar la pantalla con el nombre indicado.
3. Para la prueba 5: clic derecho sobre el texto mostrado → **Inspeccionar** y capturar el nodo `<strong>` con las entidades `&lt;` `&gt;` `&amp;`.
4. Alternativa con Postman o `curl` para validación y búsqueda: `GET http://127.0.0.1:8000/?q=faro` (el estado 400 se ve en la respuesta).

---

## 5. Estructura del proyecto

```
manage.py
requirements.txt
catalogo/                   # configuración del proyecto Django
peliculas/
  models.py                 # modelo Pelicula
  forms.py                  # validación de entradas
  consultas.py              # consultas parametrizadas (ORM y SQL explícito)
  views.py                  # vista de búsqueda
  templates/peliculas/buscar.html   # escapado en la plantilla
  management/commands/cargar_datos.py   # datos ficticios
  management/commands/probar_casos.py   # genera evidencias/resultados_pruebas.md
  tests.py                  # pruebas automáticas
capturas/                   # capturas de pantalla (se agregan al ejecutar)
evidencias/                 # resultados_pruebas.md (generado)
```
