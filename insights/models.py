from django.db import models


class DebtProjectionRequest(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    principal = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=6, decimal_places=5)
    term_years = models.PositiveSmallIntegerField()
    extra_payment = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        indexes = [models.Index(fields=["created_at"])]
