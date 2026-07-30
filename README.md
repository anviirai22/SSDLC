# Intelligent Secure SDLC Using Generative AI for Automated Threat Modeling and Security Validation

## Overview

This project presents an AI-powered Secure Software Development Lifecycle (SSDLC) framework that automates security analysis during Agile software development. The system uses Large Language Models (LLMs) to perform STRIDE-based threat modeling, generate security requirements, produce security validation artifacts, and maintain a sprint-aware security backlog for continuous security integration.

The objective is to reduce manual effort in threat modeling while enabling developers to identify and mitigate security risks early in the Software Development Lifecycle.

---

## Features

- Automated STRIDE threat identification from Agile user stories
- Security context enrichment using Generative AI
- AI-generated security requirements and mitigations
- Security validation artifact generation
- Sprint-aware security backlog management
- Multi-LLM support (Google Gemini and NVIDIA NIM)
- LLM Judge support for response evaluation
- Continuous security integration across Agile sprints

---

## System Architecture

```
User Stories
      │
      ▼
Security Context Enrichment
      │
      ▼
STRIDE Threat Modelling
      │
      ▼
Security Requirement Generation
      │
      ▼
Security Validation Generation
      │
      ▼
Security Backlog Management
      │
      ▼
Next Sprint
```

---

## Technology Stack

### Backend

- Python
- Flask

### AI Models

- Google Gemini
- NVIDIA NIM
- LLM Judge (Pluggable)

### Security

- STRIDE Threat Modeling
- Secure SDLC
- Agile Security

### Frontend

- React
- Vite

---

## Project Structure

```
intelligent-ssdlc-prototype/

├── app.py
├── security_analyzer.py
├── nvidia_analyzer.py
├── llm_judge.py
├── compare_models.py
├── requirements.txt
│
├── data/
│   ├── user_stories.json
│   ├── generated_security_artifacts.md
│   ├── generated_security_artifacts_nvidia.md
│   └── security_backlog.json
│
├── lovable-frontend/
│
└── README.md
```

---

## Installation

### Clone the repository

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### Create a virtual environment

Windows

```bash
python -m venv .venv
```

Activate

```bash
.venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_google_api_key
NVIDIA_API_KEY=your_nvidia_api_key
```

---

## Running the Backend

```bash
python app.py
```

The Flask server will start on

```
http://127.0.0.1:5000
```

---

## Running the Frontend

Navigate to the frontend directory.

```bash
cd lovable-frontend
```

Install dependencies

```bash
npm install
```

Run

```bash
npm run dev
```

---

## Workflow

1. Upload or enter Agile user stories.
2. Enrich the security context.
3. Perform STRIDE threat modeling.
4. Generate security requirements.
5. Produce validation artifacts.
6. Update the sprint security backlog.
7. Continue analysis in subsequent sprints.

---

## Example Outputs

The system automatically generates:

- STRIDE Threat Report
- Security Requirements
- Security Validation Checklist
- Security Backlog
- Sprint Analysis Report

---

## Research Contributions

This prototype demonstrates:

- Integration of Generative AI into Secure SDLC
- Automated STRIDE threat modeling
- AI-assisted security requirement generation
- Continuous security validation across Agile sprints
- Sprint-aware security backlog generation

---

## Future Enhancements

- Semgrep SAST integration
- OWASP ASVS mapping
- MITRE ATT&CK mapping
- CVE/CWE enrichment
- Retrieval-Augmented Generation (RAG) for sprint memory
- CI/CD pipeline integration
- Automated risk scoring
- Multi-agent orchestration

---

## License

This project is developed for academic and research purposes.

---



B.Tech Computer Science and Engineering (Cyber Security)

Research Project: Intelligent Secure SDLC Using Generative AI for Automated Threat Modeling and Security Validation
