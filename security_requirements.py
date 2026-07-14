# security_requirements.py

import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-3.5-flash")


def generate_security_requirements(threats):
    """
    Generate concrete security requirements from the final threat list.
    Returns a list of:
    [
        {"id":"SR-01","text":"..."},
        ...
    ]
    """

    if not threats:
        return []

    prompt = f"""
You are a Secure SDLC security architect.

Your task is to generate practical security requirements based on the identified threats.

Rules:

- Generate 1-2 security requirements per threat.
- Requirements must be:
    - specific
    - implementation-oriented
    - testable
    - concise
- Do NOT repeat the threat.
- Do NOT write explanations.
- Do NOT use generic statements like
  "implement appropriate security controls."

Return ONLY valid JSON.

Example format:

[
    {{
        "text":"Validate uploaded file MIME types on the server."
    }},
    {{
        "text":"Rename uploaded files before storage."
    }}
]

Threats:

{json.dumps(threats, indent=2)}
"""

    try:

        response = model.generate_content(prompt)

        text = (
            response.text
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        data = json.loads(text)

        requirements = []

        for i, req in enumerate(data, start=1):

            requirements.append({

                "id": f"SR-{i:02d}",

                "text": req["text"]

            })

        return requirements

    except Exception as e:

        print("Requirement generation failed:", e)

        return []