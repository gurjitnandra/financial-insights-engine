from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="DebtProjectionRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("principal", models.DecimalField(decimal_places=2, max_digits=12)),
                ("interest_rate", models.DecimalField(decimal_places=5, max_digits=6)),
                ("term_years", models.PositiveSmallIntegerField()),
                ("extra_payment", models.DecimalField(decimal_places=2, max_digits=12)),
            ],
            options={
                "indexes": [models.Index(fields=["created_at"], name="insights_de_created_7c0f4f_idx")],
            },
        ),
    ]
