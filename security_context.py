import os
import json
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

#MODEL = "qwen/qwen3-32b"
MODEL = "llama-3.3-70b-versatile"


# ==========================================================
# Prompt
# ==========================================================

SYSTEM_PROMPT = """
You are a Senior Cybersecurity Architect.

Your task is to enrich Agile user stories with security context.

Return ONLY valid JSON.

Do NOT explain anything.

Return exactly this schema:

{
    "actor": "",
    "assets": [],
    "entry_points": [],
    "trust_boundaries": [],
    "security_objectives": [],
    "security_assumptions": []
}
"""


# ==========================================================
# Generate Security Context
# ==========================================================

def enrich_story(story):

    prompt = f"""
User Story

{story["story"]}

Acceptance Criteria

{chr(10).join(story.get("criteria", []))}
"""

    try:

        response = client.chat.completions.create(

            model=MODEL,

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.2

        )

        content = response.choices[0].message.content.strip()

        # Sometimes models wrap JSON inside ```json
        if content.startswith("```"):
            content = (
                content
                .replace("```json", "")
                .replace("```", "")
                .strip()
            )

        context = json.loads(content)

    except Exception as e:

        print("Security Context Error:", e)

        context = {

            "actor": "",

            "assets": [],

            "entry_points": [],

            "trust_boundaries": [],

            "security_objectives": [],

            "security_assumptions": []

        }

    enriched_story = {

        "id": story.get("id"),

        "key": story.get("key"),

        "story": story.get("story"),

        "criteria": story.get("criteria", []),

        "security_context": context

    }

    return enriched_story


# ==========================================================
# Save Enriched Stories
# ==========================================================

def save_enriched_story(enriched_story, sprint_id):

    output_dir = Path("outputs") / f"Sprint_{sprint_id}"

    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / "enriched_stories.json"

    stories = []

    if file_path.exists():

        try:

            with open(file_path, "r", encoding="utf-8") as f:

                stories = json.load(f)

        except:

            stories = []

    stories.append(enriched_story)

    with open(file_path, "w", encoding="utf-8") as f:

        json.dump(

            stories,

            f,

            indent=4,

            ensure_ascii=False

        )

    print(f"Saved enriched story: {enriched_story['key']}")

    return file_path