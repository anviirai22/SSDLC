# Intelligent Secure SDLC Prototype

This is a simple Python prototype for the research topic:

**Intelligent Secure SDLC: Using Generative AI for Automated Threat Modelling and Security Validation**

The program contains 5 Agile user stories for a small digital wallet system. It sends those stories to Gemini and generates:

- STRIDE threats
- Security requirements
- Abuse cases
- Validation test cases
- Sprint security backlog items
- SonarQube SAST validation suggestions

## Files

- `data/user_stories.json` - the 5 user stories.
- `security_analyzer.py` - Python program that sends the stories to Gemini.
- `data/generated_security_artifacts.md` - generated output after running the program.
- `requirements.txt` - Python dependency list.

## How To Run In VS Code

1. Open VS Code.
2. Click **File > Open Folder**.
3. Select the extracted folder: `intelligent-ssdlc-prototype`.
4. Open the VS Code terminal: **Terminal > New Terminal**.
5. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

6. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

7. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

8. Set your Gemini API key:

   ```powershell
   $env:GEMINI_API_KEY="your_api_key_here"
   ```

9. Run the program:

   ```powershell
   python security_analyzer.py
   ```

10. Open the generated report:

   ```text
   data/generated_security_artifacts.md
   ```

## Research Workflow

```text
User Stories
    ↓
Gemini Analysis
    ↓
STRIDE Threats
    ↓
Security Requirements
    ↓
Abuse Cases and Test Cases
    ↓
SonarQube SAST Validation Suggestions
    ↓
Sprint Security Backlog
```

## The 5 User Stories

1. User Registration
2. User Login
3. View Balance
4. Transfer Money
5. View Transaction History

These stories are enough to demonstrate authentication, authorization, information disclosure, tampering, repudiation, and security validation.
