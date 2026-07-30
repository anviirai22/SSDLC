import json
import os

BACKLOG_FILE = "security_backlog_store.json"


def save_backlog_items(items):

    existing = load_backlog_items()

    existing.extend(items)

    with open(BACKLOG_FILE, "w", encoding="utf-8") as f:
        json.dump(
            existing,
            f,
            indent=2,
            ensure_ascii=False
        )


def load_backlog_items():

    if not os.path.exists(BACKLOG_FILE):
        return []

    with open(BACKLOG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_open_backlog_items():

    return [

        item

        for item in load_backlog_items()

        if not item.get("resolved", False)

    ]
def merge_backlog(existing_backlog, new_items, sprint_id=None):

    merged = existing_backlog.copy()

    existing_titles = {
        item.get("title", "").lower()
        for item in existing_backlog
    }

    for item in new_items:

        title = item.get("title", "").lower()

        if title not in existing_titles:

            merged.append(item)

            existing_titles.add(title)

    return merged


# -------------------------
# compatibility wrappers
# -------------------------

def load_backlog():
    data = load_backlog_items()
    print("LOADED BACKLOG:", data)
    return data


def save_backlog(items):

    with open(BACKLOG_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)

    print("Saved backlog:", len(items))