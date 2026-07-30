import json
import os
from jira import JIRA
from dotenv import load_dotenv

load_dotenv()

jira = JIRA(
    server=os.getenv("JIRA_URL"),
    basic_auth=(
        os.getenv("JIRA_EMAIL"),
        os.getenv("JIRA_TOKEN")
    )
)


def determine_priority(threat):
    """
    Convert threat severity into Jira priority.
    Falls back to impact if severity is missing.
    """

    severity = (
        threat.get("severity")
        or threat.get("impact")
        or ""
    ).lower()

    if "high" in severity:
        return "Critical"

    elif "medium" in severity:
        return "High"

    return "Medium"


def generate_acceptance_criteria(requirement_text):

    return [
        requirement_text,
        "Security testing confirms the control is enforced.",
        "No known attack path should bypass this control."
    ]


def build_jira_security_backlog(
        threats,
        requirements,
        sprint_stories,
        sprint_id
):

    backlog_items = []

    # requirements is now:
    # [
    #   {"story":"SS-2","requirements":[...]},
    #   {"story":"SS-3","requirements":[...]}
    # ]

    for story_data in requirements:

        story_id = story_data["story"]

        reqs = story_data["requirements"]

        backlog_items.append({

            "title": f"Security Story - {story_id}",

            "summary": f"Security Story - {story_id}",

            "description": "",

            "priority": "High",

            "related_user_stories": [story_id],

            "requirements": reqs,

            "related_stride_categories": [],

            "evidence": [],

            "acceptance_criteria": [],

            "issue_type": "Security Story",

            "origin_sprint": sprint_id,

            "status": "Open"

        })

    return {
        "security_backlog": backlog_items
    }


def save_security_backlog(backlog, sprint_id, consensus_threats=None, unique_threats=None, requirements=None, enriched_stories=None,):

    output_dir = os.path.join(
        "outputs",
        f"Sprint_{sprint_id}"
    )

    os.makedirs(output_dir, exist_ok=True)

    path = os.path.join(
        output_dir,
        "security_backlog.json"
    )

    with open(path, "w", encoding="utf-8") as f:

        json.dump(
            backlog,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("JSON saved.")
    # ---------------------------------
    # Save Enriched Stories
    # ---------------------------------

    if enriched_stories is not None:

        enriched_file = os.path.join(
            output_dir,
            "enriched_stories.json"
        )

        with open(enriched_file, "w", encoding="utf-8") as f:

            json.dump(
                enriched_stories,
                f,
                indent=4,
                ensure_ascii=False
            )
    # ---------------------------------
    # Save Consensus Threats
    # ---------------------------------

    if consensus_threats is not None:

        consensus_file = os.path.join(
            output_dir,
            "consensus_threats.json"
        )

        existing = []

        if os.path.exists(consensus_file):

            with open(consensus_file, "r", encoding="utf-8") as f:
                existing = json.load(f)

        existing.extend(consensus_threats)

        with open(consensus_file, "w", encoding="utf-8") as f:

            json.dump(
                existing,
                f,
                indent=4,
                ensure_ascii=False,
            )

    # ---------------------------------
    # Save Unique Threats
    # ---------------------------------

    if unique_threats is not None:

        unique_file = os.path.join(
            output_dir,
            "unique_threats.json"
        )

        existing = []

        if os.path.exists(unique_file):

            with open(unique_file, "r", encoding="utf-8") as f:
                existing = json.load(f)

        existing.extend(unique_threats)

        with open(unique_file, "w", encoding="utf-8") as f:

            json.dump(
                existing,
                f,
                indent=4,
                ensure_ascii=False,
            )

    # ---------------------------------
    # Save Security Requirements
    # ---------------------------------

    if requirements is not None:

        requirements_file = os.path.join(
            output_dir,
            "security_requirements.json"
        )

        existing = []

        if os.path.exists(requirements_file):
            with open(requirements_file, "r", encoding="utf-8") as f:
                existing = json.load(f)

        existing.extend(requirements)

        with open(requirements_file, "w", encoding="utf-8") as f:
            json.dump(
                existing,
                f,
                indent=4,
                ensure_ascii=False
            )
    print("All security artifacts saved.")

    # ----------------------------
    # Create Jira Issues
    # ----------------------------

    if not backlog.get("security_backlog"):
        print("No security backlog items to create.")
        return path
    
    for item in backlog["security_backlog"]:

        requirements_text = ""

        for req in item["requirements"]:
            requirements_text += f"• {req['text']}\n"

        try:

            jira_description = f"""
    Related User Story
    ------------------

    {item["related_user_stories"][0]}

    Sprint
    ------

    {sprint_id}

    Security Requirements
    ---------------------

    {requirements_text}
    """

            issue = jira.create_issue(
                project={"key": "SS"},
                summary=item["summary"],
                description=jira_description,
                issuetype={"name": "Story"}
            )

            print(f"Created Jira issue {issue.key}")

        except Exception as e:
            print(f"Failed to create Jira issue: {e}")

    return path