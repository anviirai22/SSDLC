import subprocess
import json
import os
from collections import defaultdict

RULE_EXPLANATIONS = {
    "python.flask.security.injection.tainted-sql-string.tainted-sql-string": {
        "title": "SQL Injection",
        "description": (
            "User-controlled input is directly concatenated into an SQL query. "
            "An attacker could manipulate the query to read or modify database data."
        ),
        "recommendation": (
            "Use parameterized queries or an ORM such as SQLAlchemy."
        ),
    },

    "python.lang.security.insecure-hash-algorithms-md5.insecure-hash-algorithm-md5": {
        "title": "Weak Cryptographic Hash",
        "description": (
            "The application uses MD5, which is considered cryptographically "
            "broken and should not be used for security-sensitive operations."
        ),
        "recommendation": (
            "Use SHA-256 or a cryptographically secure password hashing "
            "algorithm such as bcrypt or Argon2."
        ),
    },
    "python.flask.security.audit.debug-true": {
    "title": "Flask Debug Mode Enabled",
    "description": (
        "The Flask application is running with debug=True. "
        "This can expose sensitive debugging information and "
        "should never be enabled in production."
    ),
    "recommendation": (
        "Disable debug mode in production. Configure Flask "
        "using environment variables instead."
    ),
    },
}

SEVERITY_MAP = {
    "ERROR": "High",
    "WARNING": "Medium",
    "INFO": "Low"
}


def run_semgrep(code_file):
    #result_file = code_file.replace(".py", "_semgrep.json")
    result_file = code_file.with_name(code_file.stem + "_semgrep.json")
    subprocess.run(
        [
            "semgrep",
            "scan",
            "--config",
            "p/python",
            code_file,
            "--json",
            "-o",
            str(result_file),
            str(code_file)
        ],
        check=False,
    )

    print("Semgrep finished.")

    grouped_findings = defaultdict(list)
    findings = []

    if os.path.exists(result_file):

        with open(result_file, "r", encoding="utf-8") as f:
            results = json.load(f)

        for finding in results.get("results", []):

            rule_id = finding.get("check_id")
            print("Semgrep Rule:", rule_id)
            print("Full finding:", json.dumps(finding, indent=2))

            details = RULE_EXPLANATIONS.get(
                rule_id,
                {
                    "title": rule_id,
                    "description": finding.get("extra", {}).get("message", ""),
                    "recommendation": (
                        "Review this finding and apply secure coding practices."
                    ),
                },
            )

            grouped_findings[rule_id].append(
                {
                    "severity": finding.get("extra", {}).get("severity", "INFO"),
                    "title": details["title"],
                    "description": details["description"],
                    "recommendation": details["recommendation"],
                    "message": finding.get("extra", {}).get("message", ""),
                }
            )

    # Convert grouped findings into final output
    for rule_id, items in grouped_findings.items():

        first = items[0]

        findings.append(
            {
                "rule": rule_id,
                "title": first["title"],
                "severity": SEVERITY_MAP.get(
                    first["severity"],
                    first["severity"],
                ),
                "description": first["description"],
                "recommendation": first["recommendation"],
                "message": first["message"],
                "occurrences": len(items),
            }
        )

    print(f"Semgrep found {len(findings)} unique issue(s).")

    for finding in findings:
        print(finding)

    # if os.path.exists(result_file):
    #     os.remove(result_file)

    return findings