from django.db import models


class Pelicula(models.Model):
    titulo = models.CharField(max_length=150)
    director = models.CharField(max_length=100)
    anio = models.PositiveSmallIntegerField("año")
    genero = models.CharField(max_length=50)

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return f"{self.titulo} ({self.anio})"
