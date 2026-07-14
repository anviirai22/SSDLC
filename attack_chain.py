from dataclasses import dataclass
from typing import List


@dataclass
class AttackStep:
    id: str
    title: str
    description: str
    category: str
    severity: str


def generate_attack_chain(threats):
    """
    Convert detected threats into attack chains.
    """

    attack_chain = []
    stage_order = {
        "Spoofing": 1,
        "Tampering": 2,
        "Information Disclosure": 3,
        "Elevation of Privilege": 4,
        "Denial of Service": 5,
        "Repudiation": 6
    }

    threats = sorted(
        threats,
        key=lambda t: stage_order.get(t.get("category", ""), 99)
    )

    step = 1

    for t in threats:

        category = t.get("category", "")
        desc = t.get("description", "")

        if category == "Spoofing":

            attack_chain.append({
                "id": f"AC-{step}",
                "title": "Compromise Identity",
                "description": desc,
                "stage": "Initial Access",
                "severity": t.get("severity", "High")
            })

            step += 1

        elif category == "Tampering":

            attack_chain.append({
                "id": f"AC-{step}",
                "title": "Modify Data",
                "description": desc,
                "stage": "Execution",
                "severity": t.get("severity", "High")
            })

            step += 1

        elif category == "Information Disclosure":

            attack_chain.append({
                "id": f"AC-{step}",
                "title": "Steal Sensitive Information",
                "description": desc,
                "stage": "Collection",
                "severity": t.get("severity", "High")
            })

            step += 1

        elif category == "Repudiation":

            attack_chain.append({
                "id": f"AC-{step}",
                "title": "Erase Evidence",
                "description": desc,
                "stage": "Defense Evasion",
                "severity": t.get("severity", "Medium")
            })

            step += 1

        elif category == "Denial of Service":

            attack_chain.append({
                "id": f"AC-{step}",
                "title": "Disrupt Service",
                "description": desc,
                "stage": "Impact",
                "severity": t.get("severity", "High")
            })

            step += 1

        elif category == "Elevation of Privilege":

            attack_chain.append({
                "id": f"AC-{step}",
                "title": "Gain Higher Privileges",
                "description": desc,
                "stage": "Privilege Escalation",
                "severity": t.get("severity", "Critical")
            })

            step += 1

    return attack_chain