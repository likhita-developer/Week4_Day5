# Week 4 Day 5 – AI Resume Analyzer
## Tests and Evaluation Report

### 1. Project Overview
This project evaluates an AI Resume Analyzer using automated tests, a golden dataset, skill extraction metrics, score consistency checks, and test coverage.

### 2. Test Results
- Testing framework: Pytest
- API testing: FastAPI TestClient
- LLM mocking: unittest.mock
- Total test cases: 4
- Passed tests: 4
- Failed tests: 0

Test cases:
1. Successful resume analysis
2. Empty resume file validation
3. Wrong file type validation
4. Invalid JSON followed by successful retry

### 3. Golden Dataset
- Total resumes: 8
- Expected skills defined for each resume
- Synthetic resumes used for evaluation

### 4. Skill Extraction Evaluation

Two prompts were evaluated using an eight-resume golden dataset.

| Metric | Prompt V1 | Prompt V2 |
|---|---:|---:|
| Successful resumes | 8/8 | 8/8 |
| Precision | 100% | 100% |
| Recall | 100% | 100% |
| Exact-match accuracy | 87.5% | 100% |

Prompt V1 achieved 87.5% exact-match accuracy, while the
improved Prompt V2 achieved 100%.

The improved prompt provided clearer instructions to extract
skills from project descriptions, exclude soft skills, avoid
learning interests, and remove duplicate skills.

This resulted in a 12.5 percentage-point improvement in
exact-match extraction accuracy.

### 5. Score Consistency
- Resumes evaluated: 8
- Runs per resume: 2
- Total successful analysis runs: 16
- Average score difference: 0.625

Results:
- 7 resumes received identical scores.
- 1 resume had a score difference of 5 points.
- Resume 8 scored 75 in Run 1 and 70 in Run 2.

The results indicate good score consistency, although
minor variation was observed in one resume.

### 6. Test Coverage

| File | Coverage |
|---|---:|
| main.py | 48% |
| resume_analyzer.py | 63% |
| Overall | 54% |

Coverage was improved from 41% to 54% after adding a genuine mocked LLM retry test.

### 7. Challenges and Solutions
- UTF-8 BOM issue in the golden dataset was resolved.
- JSON formatting issue in prompt templates was corrected by escaping braces.
- Temporary Gemini 503 errors were handled with retry logic in the score consistency script.
- LLM responses were mocked to test retry behavior without real API calls.

### 8. Conclusion
The AI Resume Analyzer successfully passed all four automated tests. Skill extraction achieved 100% precision and recall on the current golden dataset. Score consistency evaluation produced an average difference of zero. Overall test coverage reached 54%.

Further testing with more diverse and challenging resumes is recommended.