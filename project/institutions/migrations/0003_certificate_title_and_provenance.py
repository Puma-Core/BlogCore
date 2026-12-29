from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("institutions", "0002_certificate")]

    operations = [
        migrations.AddField(
            model_name="certificate",
            name="title",
            field=models.CharField(default="", max_length=150),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="certificate",
            name="is_self_reported",
            field=models.BooleanField(default=False, editable=False),
        ),
    ]
