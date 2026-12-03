from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Pelicula",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("titulo", models.CharField(max_length=150)),
                ("director", models.CharField(max_length=100)),
                ("anio", models.PositiveSmallIntegerField(verbose_name="año")),
                ("genero", models.CharField(max_length=50)),
            ],
            options={
                "ordering": ["titulo"],
            },
        ),
    ]
