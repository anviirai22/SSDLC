import os
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

from security_analyzer import load_user_stories

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE_NVIDIA = (
    BASE_DIR / "data" / "generated_security_artifacts_nvidia.md"
)
import json

def build_nvidia_prompt(story):
    criteria = (
        story.get("criteria")
        or story.get("acceptance_criteria")
        or []
    )


    return f"""
You are a Secure SDLC expert.

Perform STRIDE threat modelling.

Use BOTH the original user story and the inferred security context.

User Story

{story["story"]}

Acceptance Criteria

{json.dumps(story.get("criteria", []), indent=2)}

Security Context

{json.dumps(story["security_context"], indent=2)}

Generate realistic STRIDE threats.

For every threat provide:

Category
Threat
Description
Reasoning
Impact
Mitigation
Severity
"""


def analyze_with_nvidia(user_stories, backlog=[]):
    """
    Analyze each user story using NVIDIA NIM.
    Uses the SAME prompt as Gemini so both outputs are comparable.
    """

    api_key = os.getenv("NVIDIA_API_KEY")

    if not api_key:
        raise RuntimeError("NVIDIA_API_KEY is missing.")

    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=api_key
    )

    full_report = []

    for story in user_stories:
        print(story.keys())

        story_id = story.get("key") or story.get("id") or "UNKNOWN"

        print(f"\n📝 Processing {story_id}...")

        story_prompt = build_nvidia_prompt(story)

        if backlog:

            backlog_lines = []

            for item in backlog:

                if isinstance(item, dict):

                    backlog_lines.append(
                        f"- {item.get('category','Unknown')}: "
                        f"{item.get('description','')}"
                    )

                elif isinstance(item, (list, tuple)) and len(item) >= 2:

                    backlog_lines.append(
                        f"- {item[0]}: {item[1]}"
                    )

            backlog_text = "\n".join(backlog_lines)
            prompt = f"""
        Previous Sprint Threat Backlog:

        {backlog_text}

        --------------------------------------------

        Current Sprint User Story:

        {story_prompt}

        While analyzing this story:

        1. Use the backlog as historical context.
        2. Avoid reporting identical threats unless they are still applicable.
        3. Identify only new or evolving threats.
        4. Mention if a previous sprint threat is still relevant.
        """

        else:

            prompt = story_prompt

        try:

            response = client.chat.completions.create(
                model="nvidia/llama-3.3-nemotron-super-49b-v1.5",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=4096,
            )

            msg = response.choices[0].message

            result = (
                msg.content
                or getattr(msg, "reasoning_content", None)
                or getattr(msg, "reasoning", None)
                or ""
            )

            print("\n================ NVIDIA CONTENT =====================\n")
            print(result[:2000])   # avoid massive console dumps
            print("\n=====================================================\n")

            if not result:
                print("❌ NVIDIA returned empty response")

            full_report.append(
                f"\n\n--- {story_id} ---\n\n{result}"
            )

        except Exception as e:

            print("\n❌ NVIDIA ERROR")
            print(e)

            full_report.append(
                f"\n\n--- {story_id} ---\n\nERROR:\n{e}"
            )

    report = "\n".join(full_report)

    print("\n================ FINAL NVIDIA REPORT ================\n")
    print(report)
    print("\n=====================================================\n")

    return report


def save_report_nvidia(report):

    OUTPUT_FILE_NVIDIA.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE_NVIDIA.write_text(
        report,
        encoding="utf-8"
    )

    print(f"\n✅ NVIDIA report saved to:\n{OUTPUT_FILE_NVIDIA}")


def main():

    stories = load_user_stories()

    print(f"Loaded {len(stories)} stories")

    report = analyze_with_nvidia(stories)

    save_report_nvidia(report)


if __name__ == "__main__":
    main()