def map_semgrep_to_threats(consensus, semgrep):

    matrix = []

    for threat in consensus:

        category = threat["category"].lower()

        gemini = True
        nvidia = True
        semgrep_match = False

        for finding in semgrep:

            rule = finding["rule"].lower()
            msg = finding["message"].lower()

            if category == "tampering":

                if "sql" in rule or "sql" in msg:
                    semgrep_match = True

            elif category == "information disclosure":

                if "debug" in rule:
                    semgrep_match = True

            elif category == "elevation of privilege":

                if "auth" in rule or "permission" in msg:
                    semgrep_match = True

            elif category == "repudiation":

                if "logging" in rule:
                    semgrep_match = True

        matrix.append({

            "threat": threat["category"],

            "gemini": gemini,

            "nvidia": nvidia,

            "semgrep": semgrep_match

        })

    return matrix