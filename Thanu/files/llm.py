
import os
import json

from groq import Groq
from dotenv import load_dotenv

load_dotenv()


class LLMPlanner:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY missing from environment"
            )

        self.client = Groq(api_key=api_key)

        self.model = "llama-3.3-70b-versatile"

    def analyze_page(self, page_text: str, filters: dict):

        prompt = f"""
You are the autonomous research planner for
Invictus-Core Node 3.

Your task is to analyze webpage content and identify
potential food importers, distributors, wholesalers,
manufacturers, and procurement companies.

USER FILTERS:
{json.dumps(filters, indent=2)}

WEBPAGE CONTENT:
{page_text[:15000]}

Identify companies relevant to the user filters.

Return ONLY valid JSON in this format:

{{
    "relevant_page": true,
    "companies": [
        {{
            "company_name": "",
            "country": "",
            "company_description": "",
            "matched_products": [],
            "evidence": "",
            "contact_name": "",
            "contact_role": "",
            "contact_email": "",
            "confidence": 0
        }}
    ],
    "next_search_suggestions": []
}}

Rules:
- Do not invent companies or contact information.
- Use only evidence present in the webpage.
- Confidence must be between 0 and 100.
- If no relevant companies are found, return an empty companies list.
- Do not include pricing, currency, trade values,
  FOB, CIF or other financial information.
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a precise autonomous "
                        "B2B company research agent. "
                        "Never fabricate evidence."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.1,
        )

        result = response.choices[0].message.content

        try:
            return json.loads(result)

        except json.JSONDecodeError:

            # Recover JSON if model added surrounding text
            start = result.find("{")
            end = result.rfind("}")

            if start != -1 and end != -1:
                return json.loads(
                    result[start:end + 1]
                )

            raise ValueError(
                "Groq returned invalid JSON"
            )
