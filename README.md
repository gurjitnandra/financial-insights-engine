# Financial Insights Engine (Django REST)

## Architecture philosophy
This codebase demonstrates a production-credible vertical slice of a Canadian fintech “financial insights” backend. The design enforces strict separation between:

- Deterministic financial computation (`insights/services/financial_calculations.py`)
- AI summarization (`insights/services/ai_summary.py`)

AI is **never** allowed to influence financial outputs.

## Deterministic vs AI separation
Deterministic logic produces a stable, testable projection and acceleration scenario using `Decimal` arithmetic (no floats). Only the deterministic results are passed into the AI layer as read-only inputs.

## Why fallback logic is critical
Fintech systems must remain available and predictable under third-party failures (timeouts, rate limits, upstream outages). The OpenAI wrapper returns a safe deterministic fallback summary if the provider call fails.

## Compliance filter
AI output is sanitized to reduce regulatory and reputational exposure (e.g., competitor names, major institutions, and example tickers). Replacements are logged.

## Routing engine
A rule-based routing engine returns the next module identifier (e.g., `budget_module` vs `investment_profile`). Routing is deterministic and scales to multi-module platforms without coupling business rules to AI.

## Run locally
1. Create a virtualenv (Python 3.11+)
2. Install deps:

```bash
pip install -r requirements.txt
```

3. Configure env (optional):

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `OPENAI_API_KEY`
- PostgreSQL: `DB_ENGINE=postgres` and `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`

4. Migrate + run:

```bash
python3 manage.py migrate
python3 manage.py runserver
```

## Run tests
```bash
pytest
```

## API
`POST /api/insights/debt-projection/`

Returns deterministic projection metrics and a compliant AI summary.

### Example input
```json
{
  "principal": "25000.00",
  "interest_rate": "0.075",
  "term_years": 5,
  "extra_payment": "200.00"
}
```

### Example output
```json
{
  "monthly_payment": "500.95",
  "total_interest": "5056.96",
  "accelerated_months_saved": 19,
  "interest_saved": "1683.24",
  "ai_summary": "Based on your inputs, the projection estimates your baseline monthly payment and total interest over the term. Adding an extra payment could reduce your payoff time by approximately 19 months and reduce interest cost by about 1683.24. This information is general and educational, and is not financial advice.",
  "next_route": "budget_module"
}
```


## Postman Collection
Import the `Financial-Insights.postman_collection.json` file into Postman to test the API endpoints.
