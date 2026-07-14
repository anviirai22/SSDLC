# threat_mapper.py

import re


SEMGREP_MAP = {

    "sql":
        "SQL Injection",

    "command":
        "Command Injection",

    "debug":
        "Information Disclosure",

    "secret":
        "Information Disclosure",

    "password":
        "Information Disclosure",

    "jwt":
        "Spoofing",

    "csrf":
        "Tampering",

    "xss":
        "Cross Site Scripting",

    "path traversal":
        "Path Traversal",

    "xxe":
        "XXE",

    "deserialization":
        "Remote Code Execution"
}


def normalize(text):

    return text.lower()


def infer_semgrep_type(message):

    text = normalize(message)

    for keyword, threat in SEMGREP_MAP.items():

        if keyword in text:

            return threat

    return "Other"


def build_validation_matrix(
    consensus,
    unique,
    semgrep
):

    matrix = []

    all_ai = consensus + unique

    for threat in all_ai:

        row = {

            "category": threat["category"],

            "description": threat["description"],

            "gemini":
                threat["source"] != "NVIDIA Only",

            "nvidia":
                threat["source"] != "Gemini Only",

            "semgrep": False,

            "semgrep_rule": None
        }

        for finding in semgrep:

            inferred = infer_semgrep_type(
                finding["message"]
            )

            if (
                inferred.lower()
                in threat["category"].lower()
            ):

                row["semgrep"] = True

                row["semgrep_rule"] = finding["rule"]

        matrix.append(row)

    return matrix