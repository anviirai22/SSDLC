def build_backlog_context(backlog):
    print("========== NEW BACKLOG BUILDER ==========")
    print(backlog)
    lines = []

    for item in backlog:

        title = (
            item.get("title")
            or item.get("text")
            or item.get("description")
            or "Unknown backlog item"
        )

        lines.append(f"- {title}")

    return "\n".join(lines)