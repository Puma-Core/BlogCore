import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("institutions", "0003_certificate_title_and_provenance")]

    operations = [
        migrations.AddField(
            model_name="certificate",
            name="link",
            field=models.URLField(
                default="",
                validators=[django.core.validators.URLValidator(schemes=["http", "https"])],
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="certificate",
            name="description",
            field=models.TextField(blank=True, default=""),
            preserve_default=False,
        ),
    ]
