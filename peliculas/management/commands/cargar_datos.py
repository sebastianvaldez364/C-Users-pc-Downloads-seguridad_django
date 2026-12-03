from django.core.management.base import BaseCommand

from peliculas.models import Pelicula

# Datos ficticios. Incluyen puntuación legítima: apóstrofo, &, ¿?, dos puntos.
DATOS = [
    ("El Faro de Cristal", "Lucía Ferrer", 2018, "Drama"),
    ("O'Brien: Regreso a casa", "Marcos Ibarra", 2021, "Aventura"),
    ("Código 404", "Renata Solís", 2020, "Ciencia ficción"),
    ("Rock & Roll Express", "Tomás Vidal", 2015, "Musical"),
    ("¿Quién robó la luna?", "Elena Paz", 2019, "Comedia"),
    ("Sombras en el Desierto", "Andrés Lozano", 2017, "Suspenso"),
    ("La Receta Secreta", "Camila Duarte", 2022, "Comedia"),
    ("Noche de Neón", "Iván Robles", 2023, "Thriller"),
    ("Mapa del Tesoro Perdido", "Valeria Cruz", 2016, "Aventura"),
    ("Órbita 9", "Diego Montoya", 2024, "Ciencia ficción"),
]


class Command(BaseCommand):
    help = "Carga películas ficticias de prueba (idempotente)."

    def handle(self, *args, **options):
        creadas = 0
        for titulo, director, anio, genero in DATOS:
            _, creada = Pelicula.objects.update_or_create(
                titulo=titulo,
                defaults={"director": director, "anio": anio, "genero": genero},
            )
            creadas += int(creada)
        self.stdout.write(
            self.style.SUCCESS(
                f"Datos listos: {creadas} nuevas, {len(DATOS) - creadas} ya existían."
            )
        )
