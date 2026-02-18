from __future__ import annotations

import logging
import os
from dataclasses import asdict
from typing import Optional

from openai import OpenAI

from insights.services.financial_calculations import DebtProjection

logger = logging.getLogger(__name__)


class OpenAIService:
    def __init__(self, *, api_key: Optional[str] = None, timeout_seconds: float = 6.0) -> None:
        self._api_key = api_key or os.getenv("OPENAI_API_KEY")
        self._timeout_seconds = timeout_seconds

    def generate_summary(self, projection: DebtProjection) -> str:
        prompt = self._build_prompt(projection)

        if not self._api_key:
            logger.warning("openai_missing_api_key")
            return self._fallback_summary(projection)

        try:
            return self._call_openai(prompt)
        except Exception:
            logger.exception("openai_failure")
            return self._fallback_summary(projection)

    def _call_openai(self, prompt: str) -> str:
        client = OpenAI(api_key=self._api_key, timeout=self._timeout_seconds)
        resp = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a financial insights assistant for Canadian consumers. "
                        "Do not mention institutions, competitor brands, or specific securities. "
                        "Use general educational language only. "
                        "Always include a short educational disclaimer."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

        content = (resp.choices[0].message.content or "").strip()
        if not content:
            raise RuntimeError("Empty OpenAI response")
        return content

    def _build_prompt(self, projection: DebtProjection) -> str:
        data = asdict(projection)
        return (
            "Summarize these debt projection results in 3-5 short sentences. "
            "Avoid naming products, banks, or tickers. "
            "Emphasize interest cost and the impact of extra payments.\n\n"
            f"Results: {data}"
        )

    def _fallback_summary(self, projection: DebtProjection) -> str:
        return (
            "Based on your inputs, the projection estimates your baseline monthly payment and total interest over the term. "
            f"Adding an extra payment could reduce your payoff time by approximately {projection.months_saved} months "
            f"and reduce interest cost by about {projection.interest_saved}. "
            "This information is general and educational, and is not financial advice."
        )
