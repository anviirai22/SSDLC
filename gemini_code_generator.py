import os
from dotenv import load_dotenv
import google.generativeai as genai
load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-3.5-flash")


def generate_code_from_story(story):

    prompt = f"""
    You are a senior Python backend developer.

    Generate the FIRST implementation of the following Agile user story.

    The code should represent what a developer would initially commit before a security review.

    Requirements:

    - Generate ONLY the code required to implement this user story.
    - The generated code should focus on the primary security-sensitive functionality described in the user story (e.g., authentication, authorization, file upload, database queries, session handling, token validation, payment processing, etc.).
    - Use Flask route(s) only if the story requires an API endpoint.
    - Use sqlite3 where appropriate.
    - Include business logic.
    - Include request handling if needed.
    - Include file handling only if required by the story.
    - Include authentication only if required by the story.
    - Include logging where appropriate.

    IMPORTANT:

    - Do NOT intentionally add security protections.
    - Do NOT generate an entire Flask application.
    - Do NOT include application startup code.
    - Do NOT include:
        - app.run(...)
        - debug=True
        - if __name__ == "__main__"

    Do NOT include:

    - file type validation
    - filename sanitization
    - path traversal protection
    - encryption
    - rate limiting
    - CSRF protection
    - XSS protection
    - SQL injection prevention libraries
    - MIME validation
    - antivirus scanning
    - security comments

    Generate realistic implementation code that a normal developer might write before security hardening.

    The generated code should naturally contain security weaknesses if they arise from implementing the story, so that static analysis tools (e.g., Semgrep) can detect them.

    Return ONLY executable Python code.

    User Story:

    {story}
"""
    print("Using API key:", os.getenv("GEMINI_API_KEY")[:10], "...")
    print("Using model:", model.model_name)
    response = model.generate_content(prompt)

    return response.text.strip().replace("```python", "").replace("```", "")