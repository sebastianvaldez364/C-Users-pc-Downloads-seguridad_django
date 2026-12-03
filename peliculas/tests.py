from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .consultas import buscar_orm, buscar_sql_parametrizado
from .forms import BusquedaForm
from .models import Pelicula


class BaseConDatos(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("cargar_datos", verbosity=0)

    def buscar(self, q):
        return self.client.get(reverse("buscar"), {"q": q})


class PruebaEntradaValida(BaseConDatos):
    def test_entrada_valida_se_acepta(self):
        r = self.buscar("faro")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "El Faro de Cristal")

    def test_formulario_acepta_valor_valido(self):
        self.assertTrue(BusquedaForm({"q": "Código 404"}).is_valid())


class PruebaEntradaInvalida(BaseConDatos):
    def test_campo_vacio_es_rechazado(self):
        r = self.buscar("")
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Escribe un título para buscar.", status_code=400)

    def test_solo_espacios_es_rechazado(self):
        r = self.buscar("     ")
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Escribe un título para buscar.", status_code=400)

    def test_demasiado_corto_es_rechazado(self):
        r = self.buscar("a")
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "al menos 2 caracteres", status_code=400)

    def test_supera_longitud_es_rechazado(self):
        r = self.buscar("a" * 101)
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "no puede superar los 100 caracteres", status_code=400)

    def test_longitud_maxima_exacta_es_valida(self):
        self.assertEqual(self.buscar("a" * 100).status_code, 200)

    def test_caracteres_de_control_son_rechazados(self):
        r = self.buscar("faro\nnuevalinea")
        self.assertEqual(r.status_code, 400)


class PruebaBusquedaConCoincidencias(BaseConDatos):
    def test_coincidencia_simple(self):
        r = self.buscar("faro")
        self.assertContains(r, "El Faro de Cristal")
        self.assertNotContains(r, "Código 404")

    def test_puntuacion_legitima_apostrofo(self):
        r = self.buscar("O'Brien")
        self.assertContains(r, "Regreso a casa")

    def test_puntuacion_legitima_ampersand(self):
        r = self.buscar("Rock & Roll")
        self.assertContains(r, "Rock &amp; Roll Express")

    def test_puntuacion_legitima_signos_espanoles(self):
        r = self.buscar("¿Quién")
        self.assertContains(r, "robó la luna")


class PruebaBusquedaSinCoincidencias(BaseConDatos):
    def test_valor_valido_inexistente(self):
        r = self.buscar("zzzxyz")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "No se encontraron coincidencias.")

    def test_payload_sql_no_devuelve_todo_el_catalogo(self):
        """Si la consulta fuera vulnerable, ' OR '1'='1 devolvería todas las filas."""
        for payload in ["' OR '1'='1", "'; DROP TABLE peliculas_pelicula; --", "x' UNION SELECT 1,2,3,4,5 --"]:
            with self.subTest(payload=payload):
                r = self.buscar(payload)
                self.assertEqual(r.status_code, 200)
                self.assertContains(r, "No se encontraron coincidencias.")
        # La tabla sigue existiendo y con todos sus datos.
        self.assertEqual(Pelicula.objects.count(), 10)

    def test_comodines_like_se_tratan_como_texto(self):
        # '%%' no debe comportarse como "todo"; no hay títulos con '%'.
        self.assertEqual(buscar_sql_parametrizado("%%"), [])
        self.assertEqual(list(buscar_orm("%%")), [])


class PruebaConsultaParametrizada(BaseConDatos):
    def test_orm_y_sql_parametrizado_dan_lo_mismo(self):
        for termino in ["faro", "Roll", "Brien", "zzz", "' OR '1'='1"]:
            with self.subTest(termino=termino):
                self.assertEqual(
                    [p.pk for p in buscar_orm(termino)],
                    [p.pk for p in buscar_sql_parametrizado(termino)],
                )


class PruebaEscapadoHTML(BaseConDatos):
    def test_etiqueta_script_se_muestra_como_texto(self):
        r = self.buscar("<script>alert(1)</script>")
        html = r.content.decode()
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertNotIn("<script>alert(1)</script>", html)

    def test_menor_mayor_y_ampersand(self):
        html = self.buscar("<b>&</b>").content.decode()
        self.assertIn("&lt;b&gt;&amp;&lt;/b&gt;", html)
        self.assertNotIn("<strong><b>", html)

    def test_comillas_no_rompen_el_atributo_value(self):
        html = self.buscar('" onfocus="alert(1)').content.decode()
        self.assertIn("&quot; onfocus=&quot;alert(1)", html)
        self.assertNotIn('value="" onfocus=', html)
