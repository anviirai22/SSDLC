import json

def load_semgrep_findings():

    encodings = [
        "utf-8-sig",
        "utf-8",
        "utf-16"
    ]

    data = None

    for enc in encodings:

        try:

            with open(
                "semgrep_results.json",
                encoding=enc
            ) as f:

                data = json.load(f)

            break

        except Exception:
            pass

    if data is None:

        raise RuntimeError(
            "Unable to read semgrep_results.json"
        )

    findings = []

    for result in data.get("results", []):

        findings.append({

            "tool": "Semgrep",

            "rule": result["check_id"],

            "file": result["path"],

            "message": result["extra"]["message"],

            "category": "Elevation of Privilege"

        })

    return findings

if __name__ == "__main__":

    findings = load_semgrep_findings()

    print(
        f"Found {len(findings)} findings"
    )

    for f in findings:

        print(f)