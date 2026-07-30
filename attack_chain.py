# from dataclasses import dataclass
# from typing import List


# @dataclass
# class AttackStep:
#     id: str
#     title: str
#     description: str
#     category: str
#     severity: str


# def generate_attack_chain(threats):
#     """
#     Convert detected threats into attack chains.
#     """

#     attack_chain = []
#     stage_order = {
#         "Spoofing": 1,
#         "Tampering": 2,
#         "Information Disclosure": 3,
#         "Elevation of Privilege": 4,
#         "Denial of Service": 5,
#         "Repudiation": 6
#     }

#     threats = sorted(
#         threats,
#         key=lambda t: stage_order.get(t.get("category", ""), 99)
#     )

#     step = 1

#     for t in threats:

#         category = t.get("category", "")
#         desc = t.get("description", "")

#         if category == "Spoofing":

#             attack_chain.append({
#                 "id": f"AC-{step}",
#                 "title": "Compromise Identity",
#                 "description": desc,
#                 "stage": "Initial Access",
#                 "severity": t.get("severity", "High")
#             })

#             step += 1

#         elif category == "Tampering":

#             attack_chain.append({
#                 "id": f"AC-{step}",
#                 "title": "Modify Data",
#                 "description": desc,
#                 "stage": "Execution",
#                 "severity": t.get("severity", "High")
#             })

#             step += 1

#         elif category == "Information Disclosure":

#             attack_chain.append({
#                 "id": f"AC-{step}",
#                 "title": "Steal Sensitive Information",
#                 "description": desc,
#                 "stage": "Collection",
#                 "severity": t.get("severity", "High")
#             })

#             step += 1

#         elif category == "Repudiation":

#             attack_chain.append({
#                 "id": f"AC-{step}",
#                 "title": "Erase Evidence",
#                 "description": desc,
#                 "stage": "Defense Evasion",
#                 "severity": t.get("severity", "Medium")
#             })

#             step += 1

#         elif category == "Denial of Service":

#             attack_chain.append({
#                 "id": f"AC-{step}",
#                 "title": "Disrupt Service",
#                 "description": desc,
#                 "stage": "Impact",
#                 "severity": t.get("severity", "High")
#             })

#             step += 1

#         elif category == "Elevation of Privilege":

#             attack_chain.append({
#                 "id": f"AC-{step}",
#                 "title": "Gain Higher Privileges",
#                 "description": desc,
#                 "stage": "Privilege Escalation",
#                 "severity": t.get("severity", "Critical")
#             })

#             step += 1

#     return attack_chain




import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_attack_chain(threats):
    """
    Generate ONE realistic sprint-level attack chain
    using all detected threats.
    """

    if not threats:
        return []

    threat_list = []

    for i, threat in enumerate(threats, start=1):

        threat_list.append(
            f"""
Threat {i}

Category: {threat.get("category","")}
Severity: {threat.get("severity","")}
Description: {threat.get("description","")}
"""
        )

    prompt = f"""
You are a senior cybersecurity penetration tester.

The following threats were detected across ONE software sprint.

{''.join(threat_list)}

Your task is to create ONE realistic attacker journey.

Rules:

- Use ONLY the supplied threats.
- Merge similar threats together.
- Never repeat the same attack stage.
- Produce between 6 and 8 stages.
- Represent how a real attacker would move through the system.
- Follow MITRE ATT&CK style phases where appropriate.
- Prefer the highest severity threat when duplicates exist.

Return ONLY valid JSON.

Format:

[
  {{
    "id":"AC-1",
    "title":"Initial Access",
    "stage":"Initial Access",
    "severity":"High",
    "description":"...",
    "related_threats":[1,2]
  }}
]

Do NOT include markdown.
Do NOT include explanations.
Only output JSON.
"""

    try:

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            temperature=0.2,

            messages=[
                {
                    "role": "system",
                    "content": "You are a cybersecurity attack path expert."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        output = response.choices[0].message.content.strip()

        output = (
            output.replace("```json", "")
                  .replace("```", "")
                  .strip()
        )

        return json.loads(output)

    except Exception as e:

        print("Attack chain generation failed:", e)

        return []