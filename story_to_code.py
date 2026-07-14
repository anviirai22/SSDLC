# story_to_code.py

def generate_code_stub(story):

    story = story.lower()

    # Video processing story
    if "video" in story:

        return """
import os

def record_customer_video(customer_id, video_data):

    filename = customer_id + ".mp4"

    with open(filename, "wb") as f:
        f.write(video_data)

def analyze_ankle_angles(video_file):

    return {
        "left_angle": 12,
        "right_angle": 15
    }
"""

    # Authentication story
    elif "login" in story or "password" in story:

        return """
def login(username, password):

    if username == "admin" and password == "password123":
        return True

    return False
"""

    # Payment story
    elif "payment" in story:

        return """
def process_payment(card_number):

    print(card_number)

    return True
"""

    # Default
    return """
def process_request():

    pass
"""