import os
import json
import re
import streamlit as st

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        raise ValueError("GROQ_API_KEY is missing. Configure it in Streamlit Secrets.")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=api_key
)

# Required output fields
REQUIRED_KEYS = [
    "revenue_actual",
    "revenue_expected",
    "eps_actual",
    "eps_expected"
]




def extract(article_text):

    if not article_text or not article_text.strip():
        raise ValueError("Article text cannot be empty.")

    prompt = f"""
You are an expert financial news data extraction assistant.

Extract financial information from the article below.

Return ONLY a valid JSON object with exactly these four keys:

{{
    "revenue_actual": null,
    "revenue_expected": null,
    "eps_actual": null,
    "eps_expected": null
}}

STRICT RULES:

1. Extract actual reported revenue.
2. Extract analyst expected revenue.
3. Extract actual reported EPS.
4. Extract analyst expected EPS.
5. Preserve currency and units exactly as stated.
6. EPS should include currency when available.
7. Use null if information is unavailable.
8. Never invent or calculate missing values.
9. Return values as strings or null.
10. Do not return Markdown or explanations.

ARTICLE:
{article_text}
"""

    try:
        # Get response from Groq
        response = llm.invoke(prompt)

        content = response.content

        if not isinstance(content, str):
            raise ValueError("Unexpected response from Groq.")

        # Remove Markdown code fences
        content = re.sub(
            r"```(?:json)?",
            "",
            content,
            flags=re.IGNORECASE
        ).strip()

        # Find JSON object
        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                f"No JSON object found. AI response: {content[:300]}"
            )

        json_text = content[start:end + 1]

        # Parse JSON
        result = json.loads(json_text)

        if not isinstance(result, dict):
            raise ValueError("LLM returned an invalid JSON object.")

        # Validate required fields
        for key in REQUIRED_KEYS:
            if key not in result:
                result[key] = None

            value = result[key]

            if value is not None and not isinstance(value, (str, int, float)):
                raise ValueError(f"Invalid value for {key}")

            if value == "":
                result[key] = None
            elif value is not None:
                result[key] = str(value)

        return {
            key: result[key]
            for key in REQUIRED_KEYS
        }

    except Exception as e:
        raise RuntimeError(
            f"Financial data extraction failed: {str(e)}"
        ) from e
