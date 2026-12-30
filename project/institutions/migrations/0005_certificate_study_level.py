from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("institutions", "0004_certificate_link_and_description")]

    operations = [
        migrations.AddField(
            model_name="certificate",
            name="study_level",
            field=models.CharField(default="", max_length=32),
            preserve_default=False,
        ),
    ]
