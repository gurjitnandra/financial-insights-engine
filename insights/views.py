import logging
import time

from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from insights.serializers import DebtProjectionSerializer
from insights.services.ai_summary import OpenAIService
from insights.services.compliance_filter import sanitize_output
from insights.services.financial_calculations import build_debt_projection
from insights.services.routing_engine import route_next

logger = logging.getLogger(__name__)


class DebtProjectionView(APIView):
    throttle_scope = "insights"

    def post(self, request: Request) -> Response:
        started = time.monotonic()

        serializer = DebtProjectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inputs = serializer.validated_data

        logger.info("insights_request principal=%s interest_rate=%s term_years=%s extra_payment=%s", inputs["principal"], inputs["interest_rate"], inputs["term_years"], inputs["extra_payment"])

        projection = build_debt_projection(
            principal=inputs["principal"],
            annual_interest_rate=inputs["interest_rate"],
            term_years=int(inputs["term_years"]),
            extra_payment=inputs["extra_payment"],
        )

        next_route = route_next(interest_saved=projection.interest_saved)

        openai_service = OpenAIService()
        ai_summary_raw = openai_service.generate_summary(projection)
        ai_summary = sanitize_output(ai_summary_raw)

        elapsed_ms = int((time.monotonic() - started) * 1000)
        logger.info(
            "insights_response monthly_payment=%s total_interest=%s months_saved=%s interest_saved=%s next_route=%s elapsed_ms=%s",
            projection.monthly_payment,
            projection.total_interest,
            projection.months_saved,
            projection.interest_saved,
            next_route,
            elapsed_ms,
        )

        return Response(
            {
                "monthly_payment": str(projection.monthly_payment),
                "total_interest": str(projection.total_interest),
                "accelerated_months_saved": projection.months_saved,
                "interest_saved": str(projection.interest_saved),
                "ai_summary": ai_summary,
                "next_route": next_route,
            }
        )
