import django.db.models.deletion
from django.db import migrations, models
import django.utils.timezone


def migrate_existing_topics(apps, schema_editor):
    Opposition = apps.get_model("catalog", "Opposition")
    Convocatoria = apps.get_model("catalog", "Convocatoria")
    Bloque = apps.get_model("catalog", "Bloque")
    Topic = apps.get_model("catalog", "Topic")

    for opposition in Opposition.objects.all().iterator():
        convocatoria = Convocatoria.objects.create(
            opposition=opposition,
            title="Convocatoria histórica",
            published_at=django.utils.timezone.localdate(),
            status="published",
        )
        bloque = Bloque.objects.create(
            convocatoria=convocatoria,
            title="Temario histórico",
            position=1,
        )
        for position, topic in enumerate(
            Topic.objects.filter(opposition_id=opposition.id).order_by("id"),
            start=1,
        ):
            topic.bloque_id = bloque.id
            topic.position = position
            topic.save(update_fields=["bloque", "position"])


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0007_usersettings"),
    ]

    operations = [
        migrations.CreateModel(
            name="Convocatoria",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(help_text="Título visible de la convocatoria.", max_length=160)),
                ("published_at", models.DateField(help_text="Fecha de publicación de la convocatoria en el BON.")),
                ("bon_reference", models.CharField(blank=True, help_text="Referencia oficial de la disposición concreta.", max_length=160)),
                ("bon_url", models.URLField(blank=True, help_text="Enlace oficial a la disposición.")),
                ("source_pdf", models.FileField(blank=True, help_text="PDF original de la convocatoria.", upload_to="convocatorias/pdfs/")),
                ("status", models.CharField(choices=[("draft", "Borrador"), ("published", "Publicada"), ("archived", "Archivada")], default="draft", help_text="Estado de publicación de la convocatoria.", max_length=12)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("opposition", models.ForeignKey(help_text="Oposición a la que pertenece esta convocatoria.", on_delete=django.db.models.deletion.CASCADE, related_name="convocatorias", to="catalog.opposition")),
            ],
            options={"ordering": ["-published_at", "-id"], "verbose_name": "convocatoria", "verbose_name_plural": "Convocatorias"},
        ),
        migrations.CreateModel(
            name="Bloque",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(help_text="Nombre de la sección del temario.", max_length=160)),
                ("position", models.PositiveIntegerField(help_text="Orden del bloque dentro de la convocatoria.")),
                ("convocatoria", models.ForeignKey(help_text="Convocatoria a la que pertenece este bloque.", on_delete=django.db.models.deletion.CASCADE, related_name="bloques", to="catalog.convocatoria")),
            ],
            options={"ordering": ["position", "id"], "verbose_name": "bloque", "verbose_name_plural": "Bloques"},
        ),
        migrations.AddField(
            model_name="topic",
            name="bloque",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name="topics", to="catalog.bloque"),
        ),
        migrations.AddField(
            model_name="topic",
            name="position",
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.RunPython(migrate_existing_topics, migrations.RunPython.noop),
        migrations.RemoveConstraint(
            model_name="topic",
            name="unique_topic_per_opposition",
        ),
        migrations.RemoveField(
            model_name="topic",
            name="opposition",
        ),
        migrations.AlterField(
            model_name="topic",
            name="bloque",
            field=models.ForeignKey(help_text="Bloque al que pertenece este tema.", on_delete=django.db.models.deletion.CASCADE, related_name="topics", to="catalog.bloque"),
        ),
        migrations.AlterField(
            model_name="topic",
            name="position",
            field=models.PositiveIntegerField(default=1, help_text="Orden del tema dentro de su bloque."),
        ),
        migrations.AlterModelOptions(
            name="topic",
            options={"ordering": ["position", "name"], "verbose_name": "tema", "verbose_name_plural": "Temas"},
        ),
        migrations.AddConstraint(
            model_name="bloque",
            constraint=models.CheckConstraint(condition=models.Q(("position__gte", 1)), name="bloque_position_gte_1"),
        ),
        migrations.AddConstraint(
            model_name="bloque",
            constraint=models.UniqueConstraint(fields=("convocatoria", "position"), name="unique_bloque_position_per_convocatoria"),
        ),
        migrations.AddConstraint(
            model_name="topic",
            constraint=models.UniqueConstraint(fields=("bloque", "slug"), name="unique_topic_per_bloque"),
        ),
        migrations.AddConstraint(
            model_name="topic",
            constraint=models.CheckConstraint(condition=models.Q(("position__gte", 1)), name="topic_position_gte_1"),
        ),
        migrations.AddConstraint(
            model_name="topic",
            constraint=models.UniqueConstraint(fields=("bloque", "position"), name="unique_topic_position_per_bloque"),
        ),
    ]
