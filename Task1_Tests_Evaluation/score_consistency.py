import json
import time
from pathlib import Path

from resume_analyzer import analyze_resume, LLMServiceError

BASE_DIR = Path(__file__).parent
DATASET_DIR = BASE_DIR / "golden_dataset"

JOB_DESCRIPTION = """
AI/ML Developer required with skills in Python, Machine Learning,
NLP, Deep Learning, SQL, software development and relevant frameworks.
"""

score_differences = []
successful_resumes = []
failed_resumes = []

def analyze_with_retry(resume_text, resume_name, run_number):
    for attempt in range(1, 4):
        try:
            return analyze_resume(resume_text, JOB_DESCRIPTION)
        except LLMServiceError as error:
            print(
                f"{resume_name} - Run {run_number}: "
                f"Temporary service error. Attempt {attempt}/3"
            )
            if attempt == 3:
                raise
            time.sleep(attempt * 5)

print("=" * 55)
print("       RESUME SCORE CONSISTENCY EVALUATION")
print("=" * 55)

for i in range(1, 9):
    resume_name = f"resume{i}.txt"
    resume_path = DATASET_DIR / resume_name

    resume_text = resume_path.read_text(encoding="utf-8-sig")

    print(f"\nResume: {resume_name}")

    try:
        result1 = analyze_with_retry(resume_text, resume_name, 1)
        score1 = result1["score"]

        time.sleep(3)

        result2 = analyze_with_retry(resume_text, resume_name, 2)
        score2 = result2["score"]

        difference = abs(score1 - score2)

        score_differences.append(difference)
        successful_resumes.append(resume_name)

        print(f"Run 1 Score: {score1}")
        print(f"Run 2 Score: {score2}")
        print(f"Score Difference: {difference}")

    except Exception as error:
        failed_resumes.append(resume_name)
        print(f"Could not evaluate {resume_name}: {error}")

    time.sleep(3)

if score_differences:
    average_difference = sum(score_differences) / len(score_differences)

    print("\n" + "=" * 55)
    print(f"Successful resumes: {len(successful_resumes)}/8")
    print(f"Average Score Difference: {average_difference:.2f}")
    print("=" * 55)
else:
    average_difference = None
    print("\nNo resumes were successfully evaluated.")

results = {
    "successful_resumes": successful_resumes,
    "failed_resumes": failed_resumes,
    "average_score_difference": (
        round(average_difference, 2)
        if average_difference is not None else None
    ),
    "individual_differences": score_differences
}

output_file = BASE_DIR / "score_consistency_results.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4)

print(f"\nResults saved to: {output_file}")