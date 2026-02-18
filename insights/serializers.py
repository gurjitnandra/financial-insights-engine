from decimal import Decimal

from rest_framework import serializers


class DebtProjectionSerializer(serializers.Serializer):
    principal = serializers.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = serializers.DecimalField(max_digits=6, decimal_places=5)
    term_years = serializers.IntegerField(min_value=1, max_value=40)
    extra_payment = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, default=Decimal("0.00"))

    def validate_interest_rate(self, value: Decimal) -> Decimal:
        if value < 0:
            raise serializers.ValidationError("interest_rate must be >= 0")
        if value > Decimal("1.0"):
            raise serializers.ValidationError("interest_rate must be expressed as a decimal (e.g., 0.075)")
        return value

    def validate_principal(self, value: Decimal) -> Decimal:
        if value <= 0:
            raise serializers.ValidationError("principal must be > 0")
        return value

    def validate_extra_payment(self, value: Decimal) -> Decimal:
        if value < 0:
            raise serializers.ValidationError("extra_payment must be >= 0")
        return value


class DebtProjectionResponseSerializer(serializers.Serializer):
    monthly_payment = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_interest = serializers.DecimalField(max_digits=14, decimal_places=2)
    accelerated_months_saved = serializers.IntegerField()
    interest_saved = serializers.DecimalField(max_digits=14, decimal_places=2)
    ai_summary = serializers.CharField()
    next_route = serializers.CharField()
