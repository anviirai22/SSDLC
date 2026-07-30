import json
import os

from jira import JIRA
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = os.getenv("JIRA_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_PROJECT = os.getenv("JIRA_PROJECT")

jira = JIRA(
    server=JIRA_URL,
    basic_auth=(JIRA_EMAIL, JIRA_API_TOKEN)
)


def create_security_backlog_in_jira(sprint_id):

    backlog_path = os.path.join(
        "outputs",
        f"Sprint_{sprint_id}",
        "security_backlog.json"
    )

    if not os.path.exists(backlog_path):
        print(f"Backlog file not found: {backlog_path}")
        return []

    with open(backlog_path, "r", encoding="utf-8") as f:
        backlog = json.load(f)

    created_issues = []

    for item in backlog.get("security_backlog", []):

        description = f"""
Description
-----------
{item.get('description', '')}

Priority
--------
{item.get('priority', '')}

Related User Stories
--------------------
{chr(10).join('- ' + s for s in item.get('related_user_stories', []))}

STRIDE Categories
-----------------
{chr(10).join('- ' + s for s in item.get('related_stride_categories', []))}

Evidence
--------
{chr(10).join('- ' + s for s in item.get('evidence', []))}

Acceptance Criteria
-------------------
{chr(10).join('- ' + s for s in item.get('acceptance_criteria', []))}
"""

        issue = jira.create_issue(
            fields={
                "project": {
                    "key": JIRA_PROJECT
                },
                "summary": item.get("summary", ""),
                "description": description,
                "issuetype": {
                    "name": "Story"
                }
            }
        )

        print(f"Created Jira issue: {issue.key}")

        created_issues.append(issue.key)

    return created_issues