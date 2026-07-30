

# security_analyzer.py
import json
import os
import re
from pathlib import Path
import traceback

from google import genai
from dotenv import load_dotenv

def clean_text(text):
    """Remove markdown formatting from LLM output."""
    if not text:
        return ""

    text = text.replace("**", "")
    text = text.replace("*", "")
    text = text.replace("`", "")
    text = text.strip()

    return text

# Load environment variables from .env file
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "user_stories.json"
OUTPUT_FILE = BASE_DIR / "data" / "generated_security_artifacts.md"


def load_user_stories():
    """Load user stories from JSON file"""
    if not INPUT_FILE.exists():
        print(f"⚠️ Warning: {INPUT_FILE} not found. Creating empty list.")
        return []
    
    with INPUT_FILE.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


# ============================================================
# UPDATED PROMPT - Only generates real threats with reasoning
# ============================================================

def build_prompt(enriched_stories):
    """Build the prompt for Gemini - ONLY generates threats with reasoning"""
    return f"""
You are a Secure SDLC assistant for a research prototype. Your task is to identify **only real, actionable threats** that fall under the STRIDE classification.

Analyze the following Agile user stories. For each story, generate **only actual threats** that could exist in the system.

**CRITICAL RULES:**
1. **DO NOT** generate headings like "1. STRIDE threats", "2. Security requirements", "3. Abuse cases", etc.
2. **DO NOT** list "Security Requirements", "Validation Test Cases", "Sprint Backlog Items", or "SAST Recommendations" as threats.
3. **ONLY** list the threats themselves, each with its STRIDE category, reasoning, impact, and mitigation.
4. **DO NOT** number your threats or use bullet points. Each threat must be a complete, self-contained paragraph.
5. Only include threats that are **directly relevant** to the given user story.
6. Each threat must include ALL of the following fields.

For each legitimate threat, provide:

**Category:** [Spoofing | Tampering | Repudiation | Information Disclosure | Denial of Service | Elevation of Privilege]
**Threat:** [A short, descriptive name for the attack]
**Description:** [What the attacker does - 2-3 sentences]
**Reasoning:** [Why this threat exists in this system and how it could be exploited - 2-4 sentences]
**Impact:** [What happens if the attack succeeds - 1-3 sentences]
**Mitigation:** [How to prevent it - 1-3 sentences]

**Example of a valid threat:**

**Category:** Elevation of Privilege
**Threat:** Unauthorized Project Access
**Description:** A malicious user modifies the project ID in an API request to access a project belonging to another designer.
**Reasoning:** The API endpoint `/api/projects/{{project_id}}` currently does not verify that the authenticated user has permission to view or modify that project. An attacker could enumerate project IDs to access sensitive client data belonging to other designers.
**Impact:** Sensitive client data could be exposed, leading to data breach and reputational damage.
**Mitigation:** Implement server-side authorization checks. Ensure `GET /api/projects/{{project_id}}` verifies that `current_user.id == project.owner_id` or `current_user.role == "admin"`.

The following are security-enriched Agile user stories.

Each story already contains inferred:

• Actor
• Assets
• Entry Points
• Trust Boundaries
• Security Objectives
• Security Assumptions

Use this information while identifying STRIDE threats.

Enriched Stories:
{json.dumps(enriched_stories, indent=2)}
"""


# ============================================================
# THREAT EXTRACTION WITH REASONING
# ============================================================

def is_valid_threat(text):

    if not isinstance(text, str):
        return False

    text = text.lower()

    junk_patterns = [

        "looking at the user story",
        "the example given",
        "perhaps the approach",
        "i think",
        "given the user's instruction",
        "not specified",
        "extracted from threat description",
        "here are the threats",
        "based on the user story",
        "analysis:",
        "summary:",
        "overall",
        "the following threats"

    ]

    return (
        len(text) > 30 and
        not any(j in text for j in junk_patterns)
    )


def extract_threats_with_reasoning(analysis_text):
    print("\n===== PARSING START =====")
    print(analysis_text[:800])
    print("=========================\n")
    """
    Extract threats WITH reasoning from the LLM output.
    Handles both the new structured format and fallback parsing.
    """
    threats = []
    
    if not analysis_text or len(analysis_text) < 10:
        print("   ⚠️ No analysis text to extract threats from")
        return threats
    
    print(f"   📊 Extracting threats from {len(analysis_text)} characters")
    
    # ============================================================
    # METHOD 1: Parse structured format (Category:, Threat:, etc.)
    # ============================================================
    
    current_threat = {}
    current_field = None  
    lines = analysis_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if line.startswith("**Category:**") or line.startswith("Category:"):

            if current_threat.get("category"):

                required = [
                    "category",
                    "threat",
                    "description",
                    "reasoning",
                    "impact",
                    "mitigation"
                ]

                if all(current_threat.get(f) for f in required):
                    threats.append(current_threat)

            current_threat = {}

            current_threat["category"] = clean_text(
                line.split(":", 1)[1]
            )

            continue
        SEVERITIES = ["Critical", "High", "Medium", "Low"]

        if line in SEVERITIES:
            current_threat["severity"] = line
            continue
        if not line:
            # If we have a complete threat with at least category and description
            required = [
                "category",
                "threat",
                "description",
                "reasoning",
                "impact",
                "mitigation"
            ]

            if all(current_threat.get(f) for f in required):
                # Fill missing fields with defaults
                fields = {
                    'threat': 'Not specified',
                    'reasoning': 'Not specified',
                    'impact': 'Not specified',
                    'mitigation': 'Not specified'
                }
                for key, default in fields.items():
                    if key not in current_threat:
                        current_threat[key] = default
                
                
                description = current_threat.get("description", "")

                if (
                    is_valid_threat(description)
                    and len(description) > 30
                ):
                    threats.append(current_threat)
                print(f"   ✅ Extracted threat: {current_threat.get('threat','Unknown')[:40]}...")
                
                current_threat = {}
            continue
        
        # Parse Category
        
        
        # Parse Threat Name
        elif line.startswith('**Threat:**') or line.startswith('Threat:'):
            current_field = "threat"
            current_threat['threat'] = clean_text(line.split(":",1)[1])
        
        # Parse Description
        elif line.startswith('**Description:**') or line.startswith('Description:'):
            current_field = "description"
            current_threat['description'] = clean_text(line.split(':', 1)[1])
        
        # Parse Reasoning
        elif line.startswith('**Reasoning:**') or line.startswith('Reasoning:'):
            current_field = "reasoning"
            current_threat['reasoning'] = clean_text(line.split(':', 1)[1])
        # Parse Impact
        elif line.startswith('**Impact:**') or line.startswith('Impact:'):
            current_field = "impact"
            current_threat['impact'] = clean_text(line.split(':', 1)[1])
        
        # Parse Mitigation
        elif line.startswith('**Mitigation:**') or line.startswith('Mitigation:'):
            current_field = "mitigation"
            current_threat['mitigation'] = clean_text(line.split(':', 1)[1])
        
        else:
            # Append to the current field if it's a continuation
            if current_threat.get('description'):
                current_threat['description'] += " " + line
            elif current_threat.get('reasoning'):
                current_threat['reasoning'] += " " + line
            elif current_threat.get('impact'):
                current_threat['impact'] += " " + line
            elif current_threat.get('mitigation'):
                current_threat['mitigation'] += " " + line
    
    # Don't forget the last threat
    if current_threat.get('category') and current_threat.get('description'):
        fields = {
            'threat': 'Not specified',
            'reasoning': 'Not specified',
            'impact': 'Not specified',
            'mitigation': 'Not specified'
        }
        for key, default in fields.items():
            if key not in current_threat:
                current_threat[key] = default
        description = current_threat.get("description", "")

        if (
            is_valid_threat(description)
            and len(description) > 30
        ):
            threats.append(current_threat)
            print(f"   ✅ Extracted threat: {current_threat.get('threat','Unknown')[:40]}...")
        print(f"   ✅ Extracted final threat: {current_threat.get('threat', 'Unknown')[:40]}...")
    
    # ============================================================
    # METHOD 2: Fallback parsing if no threats found
    # ============================================================
    
    if len(threats) == 0:
        print("   ⚠️ No threats found using structured parsing. Trying fallback...")
        
        # Look for patterns like "### Tampering" or "- Threat:"
        lines = analysis_text.split('\n')
        current_threat = {}
        in_threat = False
        
        STRIDE_CATEGORIES = [
            "Spoofing", "Tampering", "Repudiation", 
            "Information Disclosure", "Denial of Service", 
            "Elevation of Privilege"
        ]
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this is a category heading
            for category in STRIDE_CATEGORIES:
                if category in line and any(marker in line for marker in ['###', '**', ':', '-']):
                    if current_threat.get('category') and current_threat.get('description'):
                        threats.append(current_threat)
                    current_threat = {'category': category}
                    break
            
            # If we have a category and this looks like a threat line
            if current_threat.get('category') and line and not any(c in line for c in STRIDE_CATEGORIES):
                # Remove bullets
                cleaned = line
                for bullet in ['- ', '* ', '• ', '  ']:
                    if cleaned.startswith(bullet):
                        cleaned = cleaned[len(bullet):]
                        break
                
                cleaned = cleaned.replace('**', '').replace('###', '').strip()
                
                if (
                    len(cleaned) > 10
                    and not current_threat.get('description')
                    and is_valid_threat(cleaned)
                ):
                    current_threat['description'] = cleaned
                    current_threat['threat'] = cleaned[:50]
                    current_threat['reasoning'] = "Extracted from threat description"
                    current_threat['impact'] = "Not specified"
                    current_threat['mitigation'] = "Not specified"
        
        # Don't forget the last one
        if current_threat.get('category') and current_threat.get('description'):
            if 'threat' not in current_threat:
                current_threat['threat'] = current_threat['description'][:50]
            if 'reasoning' not in current_threat:
                current_threat['reasoning'] = "Extracted from threat description"
            if 'impact' not in current_threat:
                current_threat['impact'] = "Not specified"
            if 'mitigation' not in current_threat:
                current_threat['mitigation'] = "Not specified"
            threats.append(current_threat)

    filtered_threats = []

    seen = set()

    for threat in threats:
        description = threat.get("description", "")


        if not is_valid_threat(threat.get("description", "")):
            continue

        key = (
            threat.get("category", ""),
            threat.get("description", "")[:120]
        )

        if key in seen:
            continue

        seen.add(key)
        filtered_threats.append(threat)

    unique = []
    seen = set()

    for threat in filtered_threats:

        desc = threat.get("description", "").lower()

        key = (
            threat.get("category", ""),
            threat.get("threat", "").lower(),
            desc[:150]
        )

        if key in seen:
            continue

        seen.add(key)
        unique.append(threat)

    threats = unique
    
    print(f"   📊 Total threats extracted: {len(threats)}")
    print("Extracted threats:")
    for t in threats:
        print(t)
    return threats


# ============================================================
# ANALYZE WITH GEMINI
# ============================================================

def analyze_with_gemini(enriched_stories, backlog=[]):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set."
        )

    print(f"   📡 Using Gemini API with key: {api_key[:10]}...")

    if not enriched_stories:
        return "No enriched stories to analyze."

    try:

        client = genai.Client(
            api_key=api_key
        )
        backlog_text = ""

        print("BACKLOG:")
        print(backlog)

        for item in backlog:

            if not isinstance(item, dict):
                print("Skipping invalid backlog item:", item)
                continue

            if item.get("resolved") is True:
                continue

            backlog_text += (
                f"ID: {item.get('id')}\n"
                f"Title: {item.get('title')}\n"
                f"Priority: {item.get('priority')}\n"
                f"Origin Sprint: {item.get('origin_sprint')}\n"
                f"Status: {item.get('status')}\n\n"
            )
        print("ENRICHED STORIES:")
        print(enriched_stories)

        print("\nEnriching security context...")

        
        story_prompt = build_prompt(enriched_stories)

        prompt = f"""
        You are performing STRIDE threat modelling for an Agile project.

        Open Security Backlog

        {backlog_text}

        The backlog contains unresolved threats from previous sprints.

        While analysing the enriched stories:

        • Use the inferred actor.
        • Use the assets.
        • Use the trust boundaries.
        • Use the entry points.
        • Use the security assumptions.
        • Use the security objectives.

        Generate only realistic STRIDE threats.

        Avoid duplicate threats already present in the backlog.

        {story_prompt}
        """
        print("   🔄 Calling Gemini with model: gemini-2.5-flash")

        response = client.models.generate_content(
            model="models/gemini-3.5-flash",
            contents=prompt
        )

        print("   ✅ Gemini response received successfully")
        

        return response.text
    
    except Exception as e:
        print("========== GEMINI TRACEBACK ==========")
        traceback.print_exc()
        print("======================================")

        return f"❌ Gemini Error: {e}"


def save_report(report):
    """Save the generated report to a file"""
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(report, encoding="utf-8")
    print(f"📁 Report saved to: {OUTPUT_FILE}")


# ============================================================
# MAIN
# ============================================================

def main():
    """Main function to run the analyzer"""
    print("=" * 60)
    print("🔐 Security Artifacts Generator")
    print("=" * 60)
    
    user_stories = load_user_stories()
    print(f"📝 Loaded {len(user_stories)} user stories")
    
    if not user_stories:
        print("⚠️ No user stories found. Please add stories to data/user_stories.json")
        return
    
    print("🤖 Running Gemini analysis...")
    report = analyze_with_gemini(user_stories)
    
    # Extract threats with reasoning
    threats = extract_threats_with_reasoning(report)
    print(f"\n📊 Extracted {len(threats)} threats:")
    for i, t in enumerate(threats, 1):
        print(f"   {i}. {t.get('category', 'Unknown')}: {t.get('threat', 'No name')[:50]}...")
    
    if report and not report.startswith("❌"):
        save_report(report)
        print("✅ Security artifacts generated successfully!")
    else:
        print("❌ Failed to generate security artifacts")
        print(report)


if __name__ == "__main__":
    main()