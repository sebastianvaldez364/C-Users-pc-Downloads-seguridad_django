# Resultados de pruebas (generado por `python manage.py probar_casos`)

| Prueba | Entrada | Esperado | Observado | Estado |
|---|---|---|---|---|
| 1. Entrada válida | `faro` | HTTP 200, dato aceptado | HTTP 200, 1 resultado(s) | ✅ OK |
| 2. Entrada inválida (vacío) | `''` | HTTP 400 + mensaje de validación | HTTP 400, mensaje de validación | ✅ OK |
| 2. Entrada inválida (101 caracteres) | `'aaaaaaaaaa…'` | HTTP 400 + mensaje de validación | HTTP 400, mensaje de validación | ✅ OK |
| 3. Búsqueda con coincidencias | `faro` | ≥ 1 registro | HTTP 200, 1 resultado(s) | ✅ OK |
| 3. Búsqueda con coincidencias | `O'Brien` | ≥ 1 registro | HTTP 200, 1 resultado(s) | ✅ OK |
| 3. Búsqueda con coincidencias | `Rock & Roll` | ≥ 1 registro | HTTP 200, 1 resultado(s) | ✅ OK |
| 3. Búsqueda con coincidencias | `¿Quién` | ≥ 1 registro | HTTP 200, 1 resultado(s) | ✅ OK |
| 4. Búsqueda sin coincidencias | `zzzxyz` | 0 registros + mensaje | HTTP 200, 0 resultado(s) | ✅ OK |
| 4. Búsqueda sin coincidencias | `' OR '1'='1` | 0 registros + mensaje | HTTP 200, 0 resultado(s) | ✅ OK |
| 5. Escapado de datos | `<script>alert(1)</script> & <b>` | Se ve como texto; en el HTML aparece &lt; &gt; &amp; | Entidades presentes y sin <script> real | ✅ OK |
