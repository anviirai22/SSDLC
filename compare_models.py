# compare_models.py
import json
import os
import re
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


load_dotenv()

from security_analyzer import load_user_stories, analyze_with_gemini, extract_threats_with_reasoning
from nvidia_analyzer import analyze_with_nvidia

BASE_DIR = Path(__file__).resolve().parent
COMPARISON_FILE = BASE_DIR / "data" / "model_comparison_results.json"


# ============================================================
# EXTRACT THREATS WITH REASONING - UPDATED FOR NEW FORMAT
# ============================================================

def extract_threats(analysis_text):
    """
    Extract STRIDE threats from analysis text - uses the new structured format.
    This now uses the extract_threats_with_reasoning function from security_analyzer.
    """
    # Use the new extractor that handles structured threats with reasoning
    structured_threats = extract_threats_with_reasoning(analysis_text)
    
    # Convert to the old format for compatibility with existing code
    threats_by_category = {}
    
    STRIDE_CATEGORIES = [
        "Spoofing", "Tampering", "Repudiation", 
        "Information Disclosure", "Denial of Service", 
        "Elevation of Privilege"
    ]
    threats_by_category = {
    "Unknown": []
    }

    # Initialize all categories
    for category in STRIDE_CATEGORIES:
        threats_by_category[category] = []
        threats_by_category["Unknown"] = []
    
    for t in structured_threats:
        category = (
            t.get('category', 'Unknown')
            .replace('*', '')
            .strip()
            )
        # Build a rich threat description with reasoning
        threat_text = (
            t.get("threat", "")
            + " "
            + t.get("description", "")
        )
        
        category = category.strip()

        if category not in threats_by_category:
            category = "Unknown"

        threats_by_category[category].append(threat_text)
     
    # Log what we found
    total = sum(len(t) for t in threats_by_category.values())
    print(f"   📊 Extracted {total} threats with reasoning")
    
    # Remove empty categories
    return {k: v for k, v in threats_by_category.items() if v}


def calculate_similarity(text1, text2):
    """
    Calculate semantic similarity using sentence embeddings.
    Returns a score between 0 and 1.
    """

    emb1, emb2 = embedding_model.encode(
    [text1, text2]
    )

    score = cosine_similarity(
        [emb1],
        [emb2]
    )[0][0]

    return score
# ============================================================
# COMPARE OUTPUTS - WITH BETTER DEDUPLICATION
# ============================================================
def compare_outputs(gemini_text, nvidia_text):
    """Compare Gemini and NVIDIA outputs category-wise using semantic similarity."""

    print("\n" + "=" * 70)
    print("📊 COMPARE_OUTPUTS")
    print("=" * 70)

    gemini_threats = extract_threats(gemini_text)
    nvidia_threats = extract_threats(nvidia_text)

    STRIDE_CATEGORIES = [
        "Spoofing",
        "Tampering",
        "Repudiation",
        "Information Disclosure",
        "Denial of Service",
        "Elevation of Privilege"
    ]

    HIGH_THRESHOLD = 0.68

    common = []
    gemini_only = []
    nvidia_only = []

    common_count = 0
    gemini_count = 0
    nvidia_count = 0

    for category in STRIDE_CATEGORIES:

        gemini_list = gemini_threats.get(category, [])
        nvidia_list = nvidia_threats.get(category, [])

        gemini_count += len(gemini_list)
        nvidia_count += len(nvidia_list)

        matched_nvidia = set()

        print(f"\n========== {category} ==========")

        for g in gemini_list:

            best_score = 0
            best_index = -1

            for idx, n in enumerate(nvidia_list):

                score = calculate_similarity(g, n)

                print("--------------------------------")
                print("Gemini :", g[:100])
                print("NVIDIA :", n[:100])
                print(f"Similarity = {score:.2f}")

                if score > best_score:
                    best_score = score
                    best_index = idx

            if best_score >= HIGH_THRESHOLD:

                common_count += 1

                common.append({
                    "category": category,
                    "description": g
                })

                matched_nvidia.add(best_index)

            else:

                gemini_only.append({
                    "category": category,
                    "description": g
                })

        for idx, n in enumerate(nvidia_list):

            if idx not in matched_nvidia:

                nvidia_only.append({
                    "category": category,
                    "description": n
                })

    MAX_THREATS = 15

    result = {

        "timestamp": datetime.now().isoformat(),

        "gemini_threat_count": gemini_count,

        "nvidia_threat_count": nvidia_count,

        "common_threat_count": common_count,

        "gemini_only_count": len(gemini_only),

        "nvidia_only_count": len(nvidia_only),

        "common_threats": common[:MAX_THREATS],

        "gemini_only_threats": gemini_only[:MAX_THREATS],

        "nvidia_only_threats": nvidia_only[:MAX_THREATS],

        "confidence_summary": {

            "HIGH_CONFIDENCE": min(common_count, MAX_THREATS),

            "LOW_CONFIDENCE_GEMINI_ONLY": min(len(gemini_only), MAX_THREATS),

            "LOW_CONFIDENCE_NVIDIA_ONLY": min(len(nvidia_only), MAX_THREATS)

        }

    }

    print("\n" + "=" * 70)
    print("FINAL RESULTS")
    print("=" * 70)
    print(f"Gemini threats : {gemini_count}")
    print(f"NVIDIA threats : {nvidia_count}")
    print(f"Common         : {common_count}")
    print(f"Gemini only    : {len(gemini_only)}")
    print(f"NVIDIA only    : {len(nvidia_only)}")
    print("=" * 70)

    return result

# ============================================================
# MAIN FUNCTION
# ============================================================

def main():
    print("=" * 70)
    print("MULTI-LLM COMPARISON: GEMINI vs NVIDIA NIM")
    print("=" * 70)
    print()
    
    user_stories = load_user_stories()
    print(f"📝 Loading {len(user_stories)} user stories...")
    print()
    
    print("🤖 Running Gemini analysis...")
    gemini_output = analyze_with_gemini(user_stories)
    print("   ✅ Gemini complete")
    
    print("🤖 Running NVIDIA NIM analysis...")
    nvidia_output = analyze_with_nvidia(user_stories)
    print("\n================ NVIDIA RAW OUTPUT ================\n")
    print(nvidia_output)
    print("\n===================================================\n")
    print("   ✅ NVIDIA complete")
    print()
    
    print("📊 Comparing results...")
    comparison = compare_outputs(gemini_output, nvidia_output)
    
    with open(COMPARISON_FILE, 'w', encoding='utf-8') as f:
        json.dump(comparison, f, indent=2)
    
    print()
    print("=" * 70)
    print("📊 COMPARISON RESULTS SUMMARY")
    print("=" * 70)
    print(f"Gemini Threats Found: {comparison['gemini_threat_count']}")
    print(f"NVIDIA Threats Found: {comparison['nvidia_threat_count']}")
    print(f"Common Threats: {comparison['common_threat_count']} ✅ HIGH CONFIDENCE")
    print(f"Gemini Only: {comparison['gemini_only_count']} ⚠️ NEEDS REVIEW")
    print(f"NVIDIA Only: {comparison['nvidia_only_count']} ⚠️ NEEDS REVIEW")
    print()
    print("=" * 70)
    print("✅ Results saved to:")
    print(f"   {COMPARISON_FILE}")
    print("=" * 70)
    
    gemini_file = BASE_DIR / "data" / "generated_security_artifacts_gemini.md"
    gemini_file.write_text(gemini_output, encoding="utf-8")
    print(f"   Gemini output: {gemini_file}")
    
    nvidia_file = BASE_DIR / "data" / "generated_security_artifacts_nvidia.md"
    nvidia_file.write_text(nvidia_output, encoding="utf-8")
    print(f"   NVIDIA output: {nvidia_file}")
    print("=" * 70)


if __name__ == "__main__":
    main()