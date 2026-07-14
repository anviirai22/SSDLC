# app.py - Clean Version (No Mock Data)

import os

print("=" * 60)
print("NEW APP.PY LOADED - VERSION CHECK")
print("=" * 60)
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import traceback
from pathlib import Path
from security_requirements import generate_security_requirements
from gemini_code_generator import generate_code_from_story
from run_semgrep import run_semgrep
from datetime import datetime
from dotenv import load_dotenv
from threat_mapper import build_validation_matrix
from threat_validation import map_semgrep_to_threats
from attack_chain import generate_attack_chain
from semgrep_validator import load_semgrep_findings
from jira import JIRA

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

JIRA_URL = os.getenv("JIRA_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_TOKEN = os.getenv("JIRA_TOKEN")

jira = JIRA(
    server=JIRA_URL,
    basic_auth=(JIRA_EMAIL, JIRA_TOKEN)
)

# issue = jira.issue("SS-2")
# print(issue.fields.summary)
def get_story_from_jira(issue_key):
    issue = jira.issue(issue_key)

    summary = issue.fields.summary

    description = (
        issue.fields.description
        if issue.fields.description
        else ""
    )

    return {
         "key": issue.key,
        "summary": summary,
        "description": description
    }

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "threat_memory.db"

# ============================================================
# DATABASE SETUP
# ============================================================

def init_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                story TEXT,
                criteria TEXT,
                results_json TEXT,
                threat_count INTEGER,
                high_count INTEGER,
                low_count INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        print("✅ Database initialized")
    except Exception as e:
        print(f"⚠️ Database error: {e}")

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def create_user_stories_from_input(story_text, criteria_list):
    """Convert frontend input to the format expected by your analyzers"""
    return [{
        "id": "US-01",
        "title": "User Story",
        "story": story_text,
        "acceptance_criteria": criteria_list if criteria_list else ["No criteria provided"]
    }]

def normalize(text):
    return (
        text.lower()
            .replace("*", "")
            .replace(".", "")
            .strip()
    )

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def similarity(t1, t2):
    text1 = (
        t1["category"] + " " +
        t1["threat"] + " " +
        t1["description"]
    )

    text2 = (
        t2["category"] + " " +
        t2["threat"] + " " +
        t2["description"]
    )

    emb = embedding_model.encode([text1, text2])

    return cosine_similarity(
        [emb[0]],
        [emb[1]]
    )[0][0]


def compare_threat_lists(gemini, nvidia):

    HIGH_THRESHOLD = 0.72

    consensus = []
    unique = []

    matched_nvidia = set()

    counter = 1

    # -------------------------------
    # Match Gemini ↔ NVIDIA
    # -------------------------------

    for g in gemini:

        best_score = 0
        best_index = -1

        for idx, n in enumerate(nvidia):

            if idx in matched_nvidia:
                continue

            score = similarity(g, n)

            print(
                f"{g['category']} <-> {n['category']} = {score:.2f}"
            )

            if score > best_score:
                best_score = score
                best_index = idx

        if best_score >= HIGH_THRESHOLD:

            matched_nvidia.add(best_index)

            consensus.append({

                "id": f"T-{counter:03d}",

                "severity": "High",

                "category": g["category"],

                "description": g["description"],

                "source": "Both Models",

                "reasoning": g["reasoning"],

                "impact": g["impact"],

                "mitigation": g["mitigation"]

            })

        else:

            unique.append({

                "id": f"T-{counter:03d}",

                "severity": "low",

                "category": g["category"],

                "description": g["description"],

                "source": "Gemini Only",

                "reasoning": g["reasoning"],

                "impact": g["impact"],

                "mitigation": g["mitigation"]

            })

        counter += 1

    # -------------------------------
    # Remaining NVIDIA threats
    # -------------------------------

    for idx, n in enumerate(nvidia):

        if idx not in matched_nvidia:

            unique.append({

                "id": f"T-{counter:03d}",

                "severity": "Medium",

                "category": n["category"],

                "description": n["description"],

                "source": "NVIDIA Only",

                "reasoning": n["reasoning"],

                "impact": n["impact"],

                "mitigation": n["mitigation"]

            })

            counter += 1

    return consensus, unique
# ============================================================
# REAL ANALYSIS FUNCTION
# ============================================================

def run_real_analysis(story_text, criteria):
    """
    Run Gemini + NVIDIA threat analysis and combine results.
    """

    try:
        from security_analyzer import (
            analyze_with_gemini,
            extract_threats_with_reasoning
        )

        from nvidia_analyzer import (
            analyze_with_nvidia
        )

        user_stories = create_user_stories_from_input(
            story_text,
            criteria
        )
        generated_code = generate_code_from_story(story_text)
        print("\n========== GENERATED CODE ==========")
        print(generated_code)
        print("====================================\n")

        with open(
            "generated_code.py",
            "w",
            encoding="utf-8"
        ) as f:
            print("\n===== GENERATED CODE =====")
            print(generated_code[:2000])
            print("==========================\n")
            f.write(generated_code)
        semgrep_findings = run_semgrep()
            

        print("Semgrep finished.")
        

        print("Semgrep scan finished.")

        print("✅ Generated code artifact for Semgrep")

        # =====================================================
        # GEMINI
        # =====================================================

        print("Running Gemini analysis...")

        gemini_text = analyze_with_gemini(
            user_stories
        )

        if not gemini_text:
            raise RuntimeError(
                "Gemini returned empty response."
            )

        if gemini_text.startswith("❌"):
            raise RuntimeError(
                gemini_text
            )

        gemini_threats = extract_threats_with_reasoning(
            gemini_text
        )

        print(
            f"Gemini extracted {len(gemini_threats)} threats."
        )

        # =====================================================
        # NVIDIA
        # =====================================================

        print("Running NVIDIA analysis...")

        try:

            nvidia_text = analyze_with_nvidia(
                user_stories
            )

            if (
                not nvidia_text or
                str(nvidia_text).startswith("❌")
            ):

                print(
                    "NVIDIA returned an error."
                )

                nvidia_threats = []

            else:

                nvidia_threats = (
                    extract_threats_with_reasoning(
                        nvidia_text
                    )
                )

        except Exception as e:

            print(
                f"NVIDIA failed: {e}"
            )

            nvidia_threats = []

        print(
            f"NVIDIA extracted {len(nvidia_threats)} threats."
        )

        # =====================================================
        # MERGE BOTH MODELS
        # =====================================================

        consensus_threats, unique_threats = (
            compare_threat_lists(
                gemini_threats,
                nvidia_threats
            )
        )

        # =====================================================
        # SEMGREP VALIDATION
        # =====================================================

        # =====================================================
        # SEMGREP RESULTS
        # =====================================================

        print(f"Semgrep produced {len(semgrep_findings)} finding(s).")

        print(
            f"HIGH confidence: {len(consensus_threats)}"
        )

        print(
            f"LOW confidence: {len(unique_threats)}"
        )

        # =====================================================
        # SECURITY REQUIREMENTS
        # =====================================================

        all_threats = consensus_threats + unique_threats

        print("Generating security requirements...")

        requirements = generate_security_requirements(all_threats)
        validation_matrix = map_semgrep_to_threats(
        consensus_threats,
        semgrep_findings
        )

        print(f"Generated {len(requirements)} security requirements.")
        # =====================================================
        # ATTACK CHAIN
        # =====================================================

        print("Generating attack chain...")

        attack_chain = generate_attack_chain(consensus_threats + unique_threats)

        print(f"Generated {len(attack_chain)} attack steps.")

        # =====================================================
        # RETURN
        # =====================================================

        return {

            "consensus_threats": consensus_threats,

            "unique_threats": unique_threats,

            "semgrep": semgrep_findings,

            "validation_matrix": validation_matrix,

            "requirements": requirements,

            "attack_chain": attack_chain

        }

    except Exception as e:

        print(
            f"ERROR: Real analysis failed: {e}"
        )

        traceback.print_exc()

        return None
# ============================================================
# API ENDPOINTS
# ============================================================

@app.route("/api/jira/<issue_key>", methods=["GET"])
def get_jira_issue(issue_key):

    try:
        issue = get_story_from_jira(issue_key)
        return jsonify(issue)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Main endpoint - called by frontend to analyze a user story"""
    print("ANALYZE ENDPOINT FROM NEW APP.PY")

    try:
        data = request.json
        story_text = data.get('story', '')
        criteria = data.get('criteria', [])
        
        if not story_text:
            return jsonify({"error": "No story provided"}), 400
        
        print("=" * 60)
        print("📝 Received story:", story_text[:100] + "...")
        print(f"📝 Criteria: {len(criteria)} items")
        print("=" * 60)
        
        # ============================================================
        # RUN REAL ANALYSIS (No mock data)
        # ============================================================
        
        results = run_real_analysis(story_text, criteria)
        
        if results is None:
            print("❌ Real analysis failed.")
            return jsonify({
                "error": "Analysis failed",
                "message": "Please check your Gemini and NVIDIA API keys and try again."
            }), 503
        
        print(f"✅ Returning {len(results.get('consensus_threats', []))} CONSENSUS threats")
        print(f"✅ Returning {len(results.get('unique_threats', []))} UNIQUE threats")
        print("=" * 60)
        
        # Save to database
        save_to_db(story_text, criteria, results)
        
        return jsonify(results)
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        traceback.print_exc()
        return jsonify({
            "error": str(e),
            "message": "An error occurred during analysis."
        }), 500

# ============================================================
# HELPERS
# ============================================================

def save_to_db(story, criteria, results):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO analyses 
            (story, criteria, results_json, threat_count, high_count, low_count)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            story[:500],
            json.dumps(criteria[:5]),
            json.dumps(results),
            len(results.get("consensus_threats", [])) + len(results.get("unique_threats", [])),
            len(results.get("consensus_threats", [])),
            len(results.get("unique_threats", []))
        ))
        conn.commit()
        conn.close()
        print("💾 Saved to database")
    except Exception as e:
        print(f"⚠️ Could not save to database: {e}")

@app.route('/api/history', methods=['GET'])
def get_history():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT story, threat_count, high_count, low_count, created_at
            FROM analyses
            ORDER BY created_at DESC
            LIMIT 30
        ''')
        rows = cursor.fetchall()
        conn.close()
        history = [{
            "story": row[0] + "..." if len(row[0]) > 100 else row[0],
            "total": row[1],
            "high_count": row[2],
            "low_count": row[3],
            "created_at": row[4]
        } for row in rows]
        return jsonify({"history": history})
    except Exception as e:
        return jsonify({"history": [], "error": str(e)})

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

# ============================================================
# RUN THE APP
# ============================================================

if __name__ == '__main__':
    init_db()
    print("=" * 60)
    print("🛡️ TAMAC Framework - Flask Backend")
    print("=" * 60)
    print("📡 API endpoints:")
    print("   POST /api/analyze     - Analyze a user story")
    print("   GET  /api/history     - Get analysis history")
    print("   GET  /api/health      - Health check")
    print()
    print("🚀 Starting server at http://localhost:5000")
    print("=" * 60)
    debug = os.getenv("FLASK_DEBUG", "False") == "True"

    app.run(
        debug=debug,
        port=5000
    )
