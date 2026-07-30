# security_backlog.py

def build_security_backlog(requirements):
    """
    Convert generated security requirements into
    a security backlog.

    Removes duplicate requirements.
    """

    backlog = []
    seen = set()

    for req in requirements:

        text = req["text"].strip()

        if text.lower() in seen:
            continue

        seen.add(text.lower())

        # backlog.append({
        #     "id": req["id"],
        #     "title": text,
        #     "status": "Open",
        #     "priority": "Medium"
        # })

        backlog.append({
            "id": req["id"],

            "title": text,

            "description": text,

            "status": "OPEN",

            "priority": req.get("priority", "Medium"),

            "origin_sprint": req.get("origin_sprint", 1),

            "origin_story": req.get("origin_story"),

            "threat_category": req.get("threat_category"),

            "jira_key": req.get("jira_key"),

            "reviewed_in_sprints": [1],

            "created_from": "security_requirement",
            
            "resolved": False,

            "analysis_status": "PENDING",

            "last_reviewed_sprint": 1
        })
    return backlog