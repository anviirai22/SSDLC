# stride_mapper.py

def map_semgrep_to_stride(message):

    msg = message.lower()

    if "shell=true" in msg:
        return "Elevation of Privilege"

    if "command injection" in msg:
        return "Elevation of Privilege"

    if "sql injection" in msg:
        return "Tampering"

    if "hardcoded secret" in msg:
        return "Information Disclosure"

    if "password" in msg:
        return "Information Disclosure"

    if "debug=true" in msg:
        return "Information Disclosure"

    if "authentication" in msg:
        return "Spoofing"

    if "access control" in msg:
        return "Elevation of Privilege"

    return "Other"