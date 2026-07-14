import os
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

from security_analyzer import (
    load_user_stories,
    build_prompt
)

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE_NVIDIA = (
    BASE_DIR / "data" / "generated_security_artifacts_nvidia.md"
)


def analyze_with_nvidia(user_stories):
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

        print(f"\n📝 Processing {story['id']}...")

        prompt = build_prompt([story])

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
                f"\n\n--- {story['id']}: {story['title']} ---\n\n{result}"
            )

        except Exception as e:

            print("\n❌ NVIDIA ERROR")
            print(e)

            full_report.append(
                f"\n\n--- {story['id']}: {story['title']} ---\n\nERROR:\n{e}"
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