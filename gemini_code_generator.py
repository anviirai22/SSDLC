# import os
# from dotenv import load_dotenv
# #import google.generativeai as genai
# load_dotenv()

# # genai.configure(
# #     api_key=os.getenv("GEMINI_API_KEY")
# # )

# # model = genai.GenerativeModel("gemini-2.5-pro")
# from google import genai

# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# def generate_code_from_story(story):

#     prompt = f"""
#     You are a senior Python backend developer.

#     Generate the FIRST implementation of the following Agile user story.

#     The code should represent what a developer would initially commit before a security review.

#     Requirements:

#     - Generate ONLY the code required to implement this user story.
#     - The generated code should focus on the primary security-sensitive functionality described in the user story (e.g., authentication, authorization, file upload, database queries, session handling, token validation, payment processing, etc.).
#     - Use Flask route(s) only if the story requires an API endpoint.
#     - Use sqlite3 where appropriate.
#     - Include business logic.
#     - Include request handling if needed.
#     - Include file handling only if required by the story.
#     - Include authentication only if required by the story.
#     - Include logging where appropriate.

#     IMPORTANT:

#     - Do NOT intentionally add security protections.
#     - Do NOT generate an entire Flask application.
#     - Do NOT include application startup code.
#     - Do NOT include:
#         - app.run(...)
#         - debug=True
#         - if __name__ == "__main__"

#     Do NOT include:

#     - file type validation
#     - filename sanitization
#     - path traversal protection
#     - encryption
#     - rate limiting
#     - CSRF protection
#     - XSS protection
#     - SQL injection prevention libraries
#     - MIME validation
#     - antivirus scanning
#     - security comments

#     Generate realistic implementation code that a normal developer might write before security hardening.

#     The generated code should naturally contain security weaknesses if they arise from implementing the story, so that static analysis tools (e.g., Semgrep) can detect them.

#     Return ONLY executable Python code.

#     User Story:

#     {story}
# """
#     print("Using API key:", os.getenv("GEMINI_API_KEY")[:10], "...")
#     print("Using model: gemini-3.5-flash")
    
#     #response = model.generate_content(prompt)
#     try:
#         response = client.models.generate_content(
#             model="models/gemini-3.5-flash",
#             contents=prompt,
#         )

#         return (
#             response.text
#             .strip()
#             .replace("```python", "")
#             .replace("```", "")
#         )

#     except Exception as e:
#         print("❌ Gemini Code Generation Failed:", e)

#         return """
# def authenticate(username, password):
#         # Placeholder because Gemini is unavailable
#         pass
#     """
#     #return response.text.strip().replace("```python", "").replace("```", "")



import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def generate_code_from_story(story, story_id, requirements):

    prompt = f"""
Security requirements:

{json.dumps(requirements, indent=2)}
Generate secure Python code for the following user story.

User Story:
{story}

Return ONLY valid Python code.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=1200,
    )

    return response.choices[0].message.content