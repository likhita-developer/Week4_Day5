import json
import time
from pathlib import Path

from resume_analyzer import client, MODEL_NAME


# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).parent
DATASET_DIR = BASE_DIR / "golden_dataset"
GOLDEN_FILE = BASE_DIR / "golden_dataset.json"
OUTPUT_FILE = BASE_DIR / "evaluation_results.json"


# --------------------------------------------------
# PROMPT V1 - BASELINE PROMPT
# --------------------------------------------------

PROMPT_V1 = """
Extract all technical skills from the following resume.

Return the result as valid JSON in this format:
{"skills": ["Python", "Django", "SQL"]}

Resume:
{resume}
"""


# --------------------------------------------------
# PROMPT V2 - IMPROVED PROMPT
# --------------------------------------------------

PROMPT_V2 = """
You are an expert resume information extraction system.

Extract technical skills that the candidate has actually used
or has experience with.

Follow these rules carefully:

1. Identify technical skills from the Technical Skills,
   Professional Summary, and Project Experience sections.

2. Include technical skills mentioned in project descriptions,
   even if they are not repeated in the Technical Skills section.

3. Normalize variations such as RESTful APIs to REST API.

4. Do not include soft skills such as teamwork, leadership,
   communication, or problem-solving.

5. Do not include technologies the candidate only wants to learn
   or is interested in learning.

6. Do not include technologies the candidate explicitly says
   they have no experience with.

7. Remove duplicate skills.

8. Do not invent skills or infer experience that is not stated.

9. Return only valid JSON in this exact format:
   {"skills": ["Python", "Django", "SQL"]}

Resume:
{resume}
"""


# --------------------------------------------------
# SKILL NORMALIZATION
# --------------------------------------------------

ALIASES = {
    "restful api": "rest api",
    "restful apis": "rest api",
    "rest apis": "rest api",
    "nodejs": "node.js",
    "scikit learn": "scikit-learn",
    "c plus plus": "c++"
}


def normalize(skill):
    skill = skill.strip().lower()
    return ALIASES.get(skill, skill)


# --------------------------------------------------
# EXTRACT SKILLS USING GEMINI
# --------------------------------------------------

def extract_skills(resume_text, prompt_template):

    prompt = prompt_template.replace("{resume}", resume_text)

    for attempt in range(1, 4):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )

            if not response.text:
                raise ValueError("Empty response received from Gemini.")

            result = json.loads(response.text)

            if "skills" not in result or not isinstance(result["skills"], list):
                raise ValueError("Invalid skills format returned by Gemini.")

            return sorted({
                normalize(skill)
                for skill in result["skills"]
                if isinstance(skill, str) and skill.strip()
            })

        except Exception as error:
            if attempt == 3:
                raise

            print(
                f"Temporary error: {error}. "
                f"Retrying attempt {attempt + 1}/3..."
            )
            time.sleep(attempt * 5)


# --------------------------------------------------
# CALCULATE PRECISION, RECALL AND ACCURACY
# --------------------------------------------------

def calculate_metrics(expected_skills, extracted_skills):

    expected = {normalize(skill) for skill in expected_skills}
    extracted = {normalize(skill) for skill in extracted_skills}

    true_positive = len(expected.intersection(extracted))
    false_positive = len(extracted - expected)
    false_negative = len(expected - extracted)

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive > 0
        else 0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative > 0
        else 0
    )

    exact_match = expected == extracted

    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "precision": precision,
        "recall": recall,
        "exact_match": exact_match,
        "expected_skills": sorted(expected),
        "extracted_skills": sorted(extracted)
    }


# --------------------------------------------------
# EVALUATE ONE PROMPT ON ALL RESUMES
# --------------------------------------------------

def evaluate_prompt(prompt_name, prompt_template, golden_data):

    print("\n" + "=" * 60)
    print(f"EVALUATING {prompt_name}")
    print("=" * 60)

    total_tp = 0
    total_fp = 0
    total_fn = 0
    exact_matches = 0

    resume_results = []

    for index, item in enumerate(golden_data, start=1):

        resume_file = item.get("resume_file", item.get("resume"))
        expected_skills = item["expected_skills"]

        resume_path = DATASET_DIR / resume_file

        print(f"\nProcessing: {resume_file}")

        if not resume_path.exists():
            print("Resume file not found. Skipping.")
            continue

        resume_text = resume_path.read_text(encoding="utf-8-sig")

        try:
            extracted_skills = extract_skills(
                resume_text,
                prompt_template
            )

            metrics = calculate_metrics(
                expected_skills,
                extracted_skills
            )

            total_tp += metrics["true_positive"]
            total_fp += metrics["false_positive"]
            total_fn += metrics["false_negative"]

            if metrics["exact_match"]:
                exact_matches += 1

            resume_result = {
                "resume_file": resume_file,
                **metrics
            }

            resume_results.append(resume_result)

            print(f"Expected Skills: {metrics['expected_skills']}")
            print(f"Extracted Skills: {metrics['extracted_skills']}")
            print(f"Precision: {metrics['precision']:.4f}")
            print(f"Recall: {metrics['recall']:.4f}")
            print(f"Exact Match: {metrics['exact_match']}")

        except Exception as error:
            print(f"Error processing {resume_file}: {error}")

            resume_results.append({
                "resume_file": resume_file,
                "error": str(error)
            })

        time.sleep(1)

    total_resumes = len(resume_results)
    successful_resumes = sum(
        1 for result in resume_results
        if "error" not in result
    )

    overall_precision = (
        total_tp / (total_tp + total_fp)
        if total_tp + total_fp > 0
        else 0
    )

    overall_recall = (
        total_tp / (total_tp + total_fn)
        if total_tp + total_fn > 0
        else 0
    )

    extraction_accuracy = (
        exact_matches / successful_resumes
        if successful_resumes > 0
        else 0
    )

    summary = {
        "prompt": prompt_name,
        "total_resumes": total_resumes,
        "successful_resumes": successful_resumes,
        "exact_matches": exact_matches,
        "precision": round(overall_precision, 4),
        "recall": round(overall_recall, 4),
        "extraction_accuracy": round(extraction_accuracy, 4),
        "true_positive": total_tp,
        "false_positive": total_fp,
        "false_negative": total_fn,
        "resume_results": resume_results
    }

    print("\n" + "-" * 60)
    print(f"{prompt_name} SUMMARY")
    print("-" * 60)
    print(f"Successful Resumes: {successful_resumes}/{total_resumes}")
    print(f"Exact Matches: {exact_matches}")
    print(f"Overall Precision: {overall_precision:.4f}")
    print(f"Overall Recall: {overall_recall:.4f}")
    print(f"Extraction Accuracy: {extraction_accuracy:.4f}")

    return summary


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    print("=" * 60)
    print("       AI RESUME SKILL EXTRACTION EVALUATION")
    print("=" * 60)

    with open(GOLDEN_FILE, "r", encoding="utf-8-sig") as file:
        golden_data = json.load(file)

    results = {}

    results["prompt_v1"] = evaluate_prompt(
        "PROMPT V1",
        PROMPT_V1,
        golden_data
    )

    results["prompt_v2"] = evaluate_prompt(
        "PROMPT V2",
        PROMPT_V2,
        golden_data
    )

    output = {
        "project": "AI Resume Analyzer",
        "dataset_size": len(golden_data),
        "evaluation_results": results
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\n" + "=" * 60)
    print("       FINAL PROMPT COMPARISON")
    print("=" * 60)

    print(
        f"Prompt V1 Accuracy: "
        f"{results['prompt_v1']['extraction_accuracy']:.4f}"
    )

    print(
        f"Prompt V2 Accuracy: "
        f"{results['prompt_v2']['extraction_accuracy']:.4f}"
    )

    print(f"\nResults saved to: {OUTPUT_FILE}")
    print("\nEvaluation completed!")


if __name__ == "__main__":
    main()