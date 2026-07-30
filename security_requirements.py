# # security_requirements.py

# import os
# import json
# from dotenv import load_dotenv
# #import google.generativeai as genai
# from google import genai
# load_dotenv()

# client = genai.Client(
#     api_key=os.getenv("GEMINI_API_KEY")
# )


# def generate_security_requirements(threats, backlog_context=None):
#     """
#     Generate concrete security requirements from the final threat list.
#     Returns a list of:
#     [
#         {"id":"SR-01","text":"..."},
#         ...
#     ]
#     """

#     if not threats:
#         return []
#     if backlog_context is None:
#         backlog_context = []

    
#     prompt = f"""
# You are a Secure SDLC security architect.

# Your task is to generate practical security requirements based on the identified threats.

# Rules:

# - Generate 1-2 security requirements per threat.
# - Requirements must be:
#     - specific
#     - implementation-oriented
#     - testable
#     - concise
# - Do NOT repeat the threat.
# - Do NOT write explanations.
# - Do NOT use generic statements like
#   "implement appropriate security controls."

# When generating requirements:

# - Consider unresolved backlog items.
# - Do not generate requirements that already exist in the backlog.
# - Existing backlog items represent planned security work.
# - Generate requirements only for newly identified threats.

# Return ONLY valid JSON.

# Example format:

# [
#     {{
#         "text":"Validate uploaded file MIME types on the server."
#     }},
#     {{
#         "text":"Rename uploaded files before storage."
#     }}
# ]

# Threats:

# {json.dumps(threats, indent=2)}

# Backlog Context:

# {json.dumps(backlog_context, indent=2)}

# """

#     try:
#         import time
#         print("Generating requirements with Gemini...")
#         response = None
#         for attempt in range(3):
#             try:
#                 response = client.models.generate_content(
#                     model="models/gemini-3.5-flash",
#                     contents=prompt
#                 )

#                 print("Gemini requirements response received")
#                 break

#             except Exception as e:
#                 print(f"Attempt {attempt + 1} failed: {e}")

#                 if attempt == 2:
#                     raise

#                 time.sleep(5)

#         text = (
            
#             response.text
#             .replace("```json", "")
#             .replace("```", "")
#             .strip()
#         )
#         print(text)

#         data = json.loads(text)
#         print("\n===== REQUIREMENTS GENERATED =====")
#         print(data)
#         print("==================================")

#         requirements = []

#         for i, req in enumerate(data, start=1):

#             requirements.append({

#                 "id": f"SR-{i:02d}",

#                 "text": req["text"]

#             })

#         return requirements

#     except Exception as e:

#         print("Requirement generation failed:", e)
#         import traceback
#         print("\n===== REQUIREMENTS ERROR =====")
#         print(e)
#         traceback.print_exc()
#         print("==============================\n")
#         return []





# security_requirements.py

import os
import json
from dotenv import load_dotenv
load_dotenv()
from openai import OpenAI

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)



def generate_security_requirements(threats, backlog_context="", story_id="UNKNOWN"):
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
    if backlog_context is None:
        backlog_context = []
    if len(threats) > 15:
        threats = threats[:15]

    minimal_threats = [
        {
            "category": t.get("category", ""),
            "description": t.get("description", "")
        }
        for t in threats
    ]   
    minimal_backlog = []

    for item in backlog_context[:20]:
        if isinstance(item, dict):
            minimal_backlog.append({
                "category": item.get("category", ""),
                "description": item.get("description", "")
            })

    prompt = f"""
# You are a Secure SDLC security architect.

# Your task is to generate practical security requirements based on the identified threats.

# Rules:

# - Generate ONLY ONE security requirement per threat.
# - Maximum 15 requirements total.
# - Return no more than 15 JSON objects.
# - Requirements must be:
#     - specific
#     - implementation-oriented
#     - testable
#     - concise
# - Do NOT repeat the threat.
# - Do NOT write explanations.
# - Do NOT use generic statements like
#   "implement appropriate security controls."

# When generating requirements:

# - Consider unresolved backlog items.
# - Do not generate requirements that already exist in the backlog.
# - Existing backlog items represent planned security work.
# - Generate requirements only for newly identified threats.

# Return ONLY valid JSON.

# Example format:

# [
#     {{
#         "text":"Validate uploaded file MIME types on the server."
#     }},
#     {{
#         "text":"Rename uploaded files before storage."
#     }}
# ]

You are a Secure SDLC security architect.

Generate ONE implementation-ready security requirement for each threat.

Return ONLY a JSON array.

Example:

[
  {{
    "text": "Enforce HTTPS for all authenticated endpoints."
  }}
]



Threats:

{json.dumps(minimal_threats, indent=2)}

Backlog Context:

{json.dumps(minimal_backlog, indent=2)}

"""

    try:
        import time
        print("Generating requirements with Llama...")
        response = None
        for attempt in range(3):
            try:
                response = client.chat.completions.create(
                    model="nvidia/llama-3.3-nemotron-super-49b-v1.5",
                    messages=[
                        {
                            "role": "system",
                            "content":
                            "You are a security architect. Output ONLY valid JSON. Never explain anything."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.2,
                    max_tokens=800
                )

                print("Llama requirements response received")
                break

            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")

                if attempt == 2:
                    raise

                time.sleep(5)
        print("=" * 80)
        print("RAW REQUIREMENTS RESPONSE")
        print("=" * 80)
        print(response.choices[0].message.content)
        print("=" * 80)
        if (
            not response
            or not hasattr(response, "choices")
            or not response.choices
        ):
            print("Llama returned no choices")
            return []

        content = getattr(
            response.choices[0].message,
            "content",
            None
        )

        if not content:
            print("Llama returned empty content")
            return []

        import re

        text = content.replace("```json", "").replace("```", "").strip()

        print("\n========== RAW REQUIREMENTS ==========")
        print(text)
        print("======================================")

        # Extract first JSON array
        # match = re.search(r"\[[\s\S]*?\]", text)

        # if not match:
        #     print("No JSON array found.")
        #     print("Raw response was:")
        #     print(text)
        #     return []

        # text = match.group(0)

        start = text.find("[")

        end = text.rfind("]")

        if start == -1 or end == -1:
            print("No JSON found")
            print(text)
            return []

        text = text[start:end+1]
        try:
            data = json.loads(text)
            print("Requirements parsed:", len(data))
            seen = set()
            unique = []

            for req in data:

                if not isinstance(req, dict):
                    continue

                if "text" not in req:
                    continue

                txt=req["text"].strip()

                if len(txt)<15:
                    continue

                if txt in seen:
                    continue

                seen.add(txt)
                unique.append(req)

            data = unique
        except json.JSONDecodeError:
            print("Invalid JSON returned by Llama")
            print(text[:1000])
            return []
        print("\n===== REQUIREMENTS GENERATED =====")
        print(data)
        print("==================================")

        requirements = []

        for i, req in enumerate(data, start=1):

            requirements.append({

                "id": f"SR-{i:02d}",

                "text": req["text"],
                "story": story_id

            })

        return requirements

    except Exception as e:

        print("Requirement generation failed:", e)
        import traceback
        print("\n===== REQUIREMENTS ERROR =====")
        print(e)
        traceback.print_exc()
        print("==============================\n")
        return []