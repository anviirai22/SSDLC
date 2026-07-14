# # import subprocess


# # def run_semgrep():

# #     subprocess.run([
# #         "semgrep",
# #         "scan",
# #         "--config",
# #         "auto",
# #         "generated_code.py",
# #         "--json"
# #     ],
# #     stdout=open("semgrep_results.json","w"),
# #     text=True)

# # run_semgrep.py

# import subprocess

# def run_semgrep():

#     subprocess.run(
#         [
#             "semgrep",
#             "scan",
#             "--config",
#             "auto",
#             "generated_code.py",
#             "--json",
#             "-o",
#             "semgrep_results.json"
#         ],
#         check=False
#     )

#     print("Semgrep finished.")


import subprocess
import json
import os


def run_semgrep():

    subprocess.run(
[
    "semgrep",
    "scan",
    "--config",
    "p/python",
    "generated_code.py",
    "--json",
    "-o",
    "semgrep_results.json"
    ],
    check=False
    )

    print("Semgrep finished.")

    findings = []

    # Read the JSON results
    if os.path.exists("semgrep_results.json"):

        with open("semgrep_results.json", "r") as f:
            results = json.load(f)

        for finding in results.get("results", []):

            findings.append({
                "rule": finding.get("check_id"),
                "severity": finding.get("extra", {}).get("severity", "INFO"),
                "message": finding.get("extra", {}).get("message", ""),
                "line": finding.get("start", {}).get("line"),
                "path": finding.get("path")
            })

    print(f"Semgrep found {len(findings)} issue(s).")

    for f in findings:
        print(f)

    return findings