# app.py - Clean Version (No Mock Data)

import os
import threading
print("threading imported:", threading)

print("=" * 60)
print("NEW APP.PY LOADED - VERSION CHECK")
print("=" * 60)
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
from groq import Groq
import traceback
from pathlib import Path
from security_context import enrich_story, save_enriched_story
from security_requirements import generate_security_requirements
from security_backlog import build_security_backlog
from backlog_context_builder import build_backlog_context
from concurrent.futures import ThreadPoolExecutor, as_completed
from gemini_code_generator import generate_code_from_story

from run_semgrep import run_semgrep
from datetime import datetime
from dotenv import load_dotenv
from threat_mapper import build_validation_matrix
from threat_validation import map_semgrep_to_threats
from attack_chain import generate_attack_chain
from semgrep_validator import load_semgrep_findings
from jira import JIRA
from pathlib import Path
from backlog_manager import (
    load_backlog,
    save_backlog,
    merge_backlog
)

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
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
    user_story_id = summary.split()[0]

    description = (
        issue.fields.description
        if issue.fields.description
        else ""
    )
    return {
        "id": issue.key,
        "key": issue.key,
        #"story_id": user_story_id,
        "story": summary + "\n\n" + description,
        "criteria": []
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

def create_user_stories_from_input(story_text, criteria_list, security_context=None):
    """Convert frontend input to the format expected by your analyzers"""
    return [{
        "id": "US-01",
        "title": "User Story",
        "story": story_text,
        "security_context":security_context,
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

def remove_duplicate_threats(threats):

    THRESHOLD = 0.85

    unique = []

    for threat in threats:

        duplicate = False

        for existing in unique:

            score = similarity(threat, existing)

            if score >= THRESHOLD:
                duplicate = True
                break

        if not duplicate:
            unique.append(threat)

    return unique


def compare_threat_lists(gemini, nvidia):

    HIGH_THRESHOLD = 0.70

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
                f"{g['category']} <-> {n['category']} = {score:.5f}"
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

                "severity": "Low",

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

def run_real_analysis(story_text, criteria,  story_id="US-01", sprint_id="SPRINT-1", security_context=None):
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
            criteria,
            security_context
        )

        # =====================================================
        # Generate implementation code
        # =====================================================

        # =====================================================
        # GEMINI
        # =====================================================
        backlog = load_backlog()
        backlog_context = build_backlog_context(
            backlog
        )
        print("Backlog context size:", len(backlog_context))

        print("Running Gemini analysis...")

        try:

            gemini_text = analyze_with_gemini(
                user_stories,
                backlog
            )
            #enriched_stories = analyze_with_gemini.enriched_stories

            if (
                not gemini_text
                or str(gemini_text).startswith("❌")
            ):
                print("Gemini unavailable.")
                gemini_threats = []

            else:

                gemini_threats = (
                    extract_threats_with_reasoning(
                        gemini_text
                    )
                )

        except Exception as e:

            print(f"Gemini failed: {e}")

            gemini_threats = []

        print(
            f"Gemini extracted {len(gemini_threats)} threats."
        )

        # =====================================================
        # NVIDIA
        # =====================================================

        print("Running NVIDIA analysis...")

        try:

            nvidia_text = analyze_with_nvidia(
                user_stories, backlog
            )
            print("\n" + "="*80)
            print("NVIDIA RAW RESPONSE")
            print("="*80)
            print(nvidia_text)
            print("="*80)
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
                nvidia_threats = remove_duplicate_threats(
                    nvidia_threats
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
        if gemini_threats and nvidia_threats:

            consensus_threats, unique_threats = (
                compare_threat_lists(
                    gemini_threats,
                    nvidia_threats
                )
            )

        elif nvidia_threats:

            consensus_threats = []

            unique_threats = []

            for i, threat in enumerate(nvidia_threats, start=1):

                unique_threats.append({
                    "id": f"T-{i:03d}",
                    "severity": "Medium",
                    "category": threat["category"],
                    "description": threat["description"],
                    "source": "NVIDIA Only",
                    "reasoning": threat["reasoning"],
                    "impact": threat["impact"],
                    "mitigation": threat["mitigation"]
                })

        else:

            raise RuntimeError(
                "No threats produced by either model."
            )

        # =====================================================
        # SEMGREP VALIDATION
        # =====================================================

        # =====================================================
        # SEMGREP RESULTS
        # =====================================================


        # =====================================================
        # SECURITY REQUIREMENTS
        # =====================================================

        all_threats = consensus_threats + unique_threats

        print("Generating security requirements...")
        print("=" * 80)
        print("TOTAL THREATS SENT:", len(all_threats))
        print("=" * 80)

        requirements = generate_security_requirements(all_threats, backlog_context, story_id)
        print("=" * 60)
        print("Requirements generated:", len(requirements))
        print(requirements)
        print("=" * 60)
        from backlog_generator import (
            build_jira_security_backlog,
            save_security_backlog
        )
        print("\n========== GENERATED REQUIREMENTS ==========")
        print(requirements)
        print("Requirement count:", len(requirements))
        print("============================================\n")


        print(f"Generated {len(requirements)} security requirements.")
        print("Generating secure code...")

        generated_code = generate_code_from_story(
            story_text,
            story_id,
            requirements
        )

        safe_story_id = story_id.replace("/", "_").replace(" ", "_")

        output_dir = Path("generated_code") / sprint_id
        output_dir.mkdir(parents=True, exist_ok=True)

        code_file = output_dir / f"{safe_story_id}.py"

        with open(code_file, "w", encoding="utf-8") as f:
            f.write(generated_code)

        print("Secure code generated.")
        print("Running Semgrep...")

        semgrep_findings = run_semgrep(code_file)

        for finding in semgrep_findings:
            finding["story"] = story_id

        print(f"Semgrep produced {len(semgrep_findings)} finding(s).")

        print("Building security backlog...")

        new_backlog_items = build_security_backlog(requirements)
        print("\n========== NEW BACKLOG ITEMS ==========")
        print(new_backlog_items)
        print("Count:", len(new_backlog_items))
        print("=======================================\n")

        security_backlog = merge_backlog(
            backlog,
            new_backlog_items,
            sprint_id
        )

        save_backlog(security_backlog)

        print(f"Generated {len(security_backlog)} backlog items.")

        validation_matrix = map_semgrep_to_threats(
            consensus_threats,
            semgrep_findings
        )
        # =====================================================
        # ATTACK CHAIN
        # =====================================================

        print("Generating attack chain...")
        important_threats = (
            consensus_threats +
            [
                t for t in unique_threats
                if t["severity"] in ("High", "Medium")
            ]
        )

        attack_chain = generate_attack_chain(important_threats)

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

            "security_backlog": security_backlog,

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
    
# @app.route("/api/jira/sprint1", methods=["GET"])
# def get_sprint1():

#     sprint_stories = ["SS-2", "SS-3", "SS-4"]

#     stories = []

#     for key in sprint_stories:
#         stories.append(get_story_from_jira(key))

#     return jsonify(stories)
@app.route("/api/jira/sprint/<sprint_name>", methods=["GET"])
def get_sprint(sprint_name):

    issues = jira.search_issues(
        f'project = SS AND Sprint = "{sprint_name}"'
    )

    stories = []
    print("Issues found:", len(issues))


    for issue in issues:
        print(issue.key)
        stories.append(get_story_from_jira(issue.key))

    print("Stories returned:")
    print(stories)
    return jsonify(stories)
@app.route('/api/analyze', methods=['POST'])
def analyze():
    
    """Main endpoint - called by frontend to analyze a user story"""
    print("\n🔥 ANALYZE ROUTE HIT 🔥")
    print("ANALYZE ENDPOINT FROM NEW APP.PY")

    try:
        data = request.json
        story_text = data.get('story', '')
        criteria = data.get('criteria', [])
        story_id = data.get("storyId", "US-01")
        sprint_id = data.get("sprint", "SPRINT-1")
        
        if not story_text:
            return jsonify({"error": "No story provided"}), 400
        
        print("=" * 60)
        print("📝 Received story:", story_text[:100] + "...")
        print(f"📝 Criteria: {len(criteria)} items")
        print("=" * 60)
        
        # ============================================================
        # RUN REAL ANALYSIS (No mock data)
        # ============================================================
        
        results = run_real_analysis(story_text, criteria, story_id)
        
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
    
@app.route("/api/analyze_sprint", methods=["POST"])
def analyze_sprint_endpoint():

    try:

        data = request.json

        sprint_id = data.get("sprint", "SPRINT-1")

        stories = data.get("stories", [])

        if not stories:
            return jsonify({
                "error": "No stories received"
            }), 400

        results = analyze_sprint(
            sprint_id,
            stories
        )

        return jsonify(results)

    except Exception as e:

        traceback.print_exc()

        return jsonify({
            "error": str(e)
        }), 500
    

# ============================================================
# HELPERS
# ============================================================

def analyze_single_story(enriched_story, sprint_id):
    """
    Analyze one Jira story.
    Runs in its own thread.
    """

    #jira_story = get_story_from_jira(story["key"])
    # ----------------------------------------
    # Security Context Enrichment
    # ----------------------------------------

    

    # result = run_real_analysis(

    #     enriched_story["original_story"],

    #     enriched_story["acceptance_criteria"],

    #     enriched_story["story_id"],

    #     sprint_id,

    #     security_context=enriched_story["security_context"]

    # )
    
    result = run_real_analysis(

        enriched_story["story"],

        enriched_story["criteria"],

        enriched_story["key"],

        sprint_id,

        security_context=enriched_story["security_context"]

    )
    if result:

        save_to_db(
            enriched_story["story"],
            enriched_story["criteria"],
            result
        )

    return result

def analyze_sprint(sprint_id, stories):

    sprint_results = []

    all_consensus = []
    all_unique = []
    all_semgrep = []
    all_requirements = []
    all_attack_chain = []
    # ----------------------------------
    # Security Context Enrichment
    # ----------------------------------

    from concurrent.futures import ThreadPoolExecutor

    # Fetch all Jira stories first
    jira_stories = [
        get_story_from_jira(story["key"])
        for story in stories
    ]

    # Enrich ALL stories in parallel
    with ThreadPoolExecutor(max_workers=3) as executor:

        enriched_stories = list(
            executor.map(enrich_story, jira_stories)
        )

    # Save them after enrichment
    for enriched_story in enriched_stories:

        save_enriched_story(
            enriched_story,
            sprint_id
        )
    with ThreadPoolExecutor(max_workers=4) as executor:

        futures = {
            executor.submit(analyze_single_story, enriched_story, sprint_id): enriched_story
            for enriched_story in enriched_stories
        }

        for future in as_completed(futures):

            enriched_story = futures[future]

            result = future.result()

            if result is None:
                continue

            sprint_results.append(result)

            all_consensus.extend(result["consensus_threats"])
            all_unique.extend(result["unique_threats"])
            all_semgrep.extend(result["semgrep"])

            # Keep requirements grouped by story
            all_requirements.append({
                "story": enriched_story["key"],
                "requirements": result["requirements"]
            })
            all_attack_chain.extend(result["attack_chain"])
        
    from collections import defaultdict

    grouped = defaultdict(list)

    for finding in all_semgrep:
        grouped[finding["rule"]].append(finding)

    merged_semgrep = []

    for rule, items in grouped.items():

        first = items[0]

        merged_semgrep.append({
            **first,
            "occurrences": len(items),
            "stories": [i["story"] for i in items]
        })

    # Save everything into backlog

    from backlog_generator import (
        build_jira_security_backlog,
        save_security_backlog
    )

    # Flatten requirements
    flat_requirements = []

    for story_req in all_requirements:
        flat_requirements.extend(story_req["requirements"])

    # Build one backlog for the entire sprint
    jira_backlog = build_jira_security_backlog(
        threats=all_consensus + all_unique,
        requirements=all_requirements,
        sprint_stories=stories,
        sprint_id=sprint_id
    )

    save_security_backlog(
        jira_backlog,
        sprint_id,
        consensus_threats=all_consensus,
        unique_threats=all_unique,
        requirements=flat_requirements,
        enriched_stories=enriched_stories 
    )
    save_to_backlog(
        sprint_id,
        all_consensus + all_unique,
        all_requirements
    )

    return {

        #"stories_analyzed": len(sprint_results),

        "consensus_threats": all_consensus,

        "unique_threats": all_unique,

        "semgrep": merged_semgrep,

        "requirements": all_requirements,

        "attack_chain": all_attack_chain

    }
def load_backlog_from_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, description
        FROM threat_backlog
    """)

    rows = cursor.fetchall()
    conn.close()

    backlog = []

    for category, description in rows:
        backlog.append({
            "category": category,
            "description": description
        })

    return backlog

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
def save_to_backlog(
    sprint_id,
    threats,
    requirements
):
    try:

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Save threats

        for threat in threats:

            cursor.execute("""
            INSERT INTO threat_backlog
            (
                sprint_id,
                threat_id,
                category,
                description,
                source
            )
            VALUES (?, ?, ?, ?, ?)
            """, (
                sprint_id,
                threat.get("id"),
                threat.get("category"),
                threat.get("description"),
                threat.get("source")
            ))

        # Save requirements

        # for idx, req in enumerate(requirements):

        #     cursor.execute("""
        #     INSERT INTO requirement_backlog
        #     (
        #         sprint_id,
        #         requirement_id,
        #         requirement_text
        #     )
        #     VALUES (?, ?, ?)
        #     """, (
        #         sprint_id,
        #         f"SR-{idx+1:03d}",
        #         str(req)
        #     ))
        for story_req in requirements:

            story_id = story_req["story"]

            for idx, req in enumerate(story_req["requirements"]):

                cursor.execute("""
                INSERT INTO requirement_backlog
                (
                    sprint_id,
                    requirement_id,
                    requirement_text
                )
                VALUES (?, ?, ?)
                """, (
                    sprint_id,
                    f"{story_id}-SR-{idx+1:02d}",
                    req["text"]
                ))
        conn.commit()
        conn.close()

        print("💾 Saved to backlog")

    except Exception as e:

        print(
            f"⚠️ Could not save backlog: {e}"
        )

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

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS threat_backlog (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sprint_id TEXT,
                threat_id TEXT,
                category TEXT,
                description TEXT,
                source TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS requirement_backlog (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sprint_id TEXT,
                requirement_id TEXT,
                requirement_text TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

        print("✅ Database initialized")

    except Exception as e:
        print(f"⚠️ Database error: {e}")

    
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
