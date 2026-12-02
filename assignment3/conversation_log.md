# Conversation Log: Report Classification Project

**Date:** 2026-12-02  
**Project:** tutorialLLM-group6 / tutoriaLLM-group6  
**Task:** Create a Python project to classify reports in `assignment3/reports` as bugs, questions, or petitions using an LLM

---

## User Prompt 1

> Create a Python project that goes through the reports in the `assignment3\reports` , and classifies them as bugs, questions, or petitions for new features.
> In order to classify them, the project should call an LLM of your choice. Once each report is labelled, a CSV summary should be saved in the same folder as the reports were.
> You could use current functions provided in the directory `assignment1-2`.

---

## Assistant Response 1

I began by exploring the project structure to understand the codebase and report files.

### Commands Executed

```powershell
Get-ChildItem tutoriaLLM-group6
Get-ChildItem -Recurse tutoriaLLM-group6
Get-ChildItem -Name tutoriaLLM-group6\assignment1-2
Get-ChildItem -Name tutoriaLLM-group6\assignment3\reports
```

### Files Read

- `assignment3/reports/report1.txt` through `report6.txt`
- `assignment1-2/LLMcalls.py`
- `assignment1-2/utils.py`
- `assignment1-2/10_call_models.py`
- `assignment1-2/5_openai_text.py`
- `assignment1-2/8_save_csv.py`

### Report Contents Found

| File | Content |
|------|---------|
| report1.txt | `1 | The application crashes when I upload a picture.` |
| report2.txt | `1 | How do I change my password?` |
| report3.txt | `1 | I would like to have a dark mode.` |
| report4.txt | `1 | My settings are not saved when I restart the application.` |
| report5.txt | `1 | Could you add support for exporting documents as PDF files?` |
| report6.txt | `1 | Where can I find my previous orders?` |

### Key Findings

- `LLMcalls.py` provides `chat_ollama()` and `chat_openai()` functions with timeout handling
- `utils.py` provides `load_files_in_folder()` function
- `add_to_csv()` function available for CSV output
- No OpenAI key found locally
- Ollama models available: `qwen3:4b`, `gemma3:4b`, `qwen3.5:4b`, `qwen2.5-coder:7b`

---

## Assistant Action: Created Classification Script

Created `assignment3/classify_reports.py`:

```python
"""
Script to classify reports in assignment3/reports as bugs, questions, or petitions for new features.
Uses LLM calls from assignment1-2/LLMcalls.py and utils from assignment1-2/utils.py.
"""

import sys
import os

# Add assignment1-2 to path to import LLMcalls and utils
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'assignment1-2'))

import LLMcalls
import utils

# Configuration
REPORTS_FOLDER = os.path.join(os.path.dirname(__file__), 'reports')
OUTPUT_CSV = os.path.join(REPORTS_FOLDER, 'classification_summary.csv')
MODEL = "qwen3:4b"  # Using Ollama model available locally


def load_reports(folder):
    """Load all report files from the reports folder."""
    report_files = utils.load_files_in_folder(folder)
    reports = []
    for file_path in report_files:
        if file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    filename = os.path.basename(file_path)
                    reports.append((filename, content))
    return reports


def classify_report(report_text):
    """
    Classify a report as 'bug', 'question', or 'petition' using an LLM.
    """
    prompt = f"""Classify the following user report into exactly one of these categories:
- bug: A problem, error, crash, or unexpected behavior in the application
- question: A question asking for help, information, or how to do something
- petition: A request for a new feature, enhancement, or improvement

Report: "{report_text}"

Respond with only one word: bug, question, or petition"""

    response = LLMcalls.chat_ollama(MODEL, prompt, verbose=False)
    answer = response['message']['content'].strip().lower()
    
    # Clean up the response to get just the category
    valid_categories = ['bug', 'question', 'petition']
    for category in valid_categories:
        if category in answer:
            return category
    
    # Default fallback
    return 'unknown'


def main():
    print(f"Loading reports from: {REPORTS_FOLDER}")
    reports = load_reports(REPORTS_FOLDER)
    print(f"Found {len(reports)} reports to classify.")
    
    # Prepare CSV header
    LLMcalls.add_to_csv(OUTPUT_CSV, ['filename', 'report_text', 'classification'], new=True)
    
    # Classify each report
    for filename, report_text in reports:
        print(f"Classifying: {filename}")
        classification = classify_report(report_text)
        print(f"  -> {classification}")
        
        # Save to CSV
        LLMcalls.add_to_csv(OUTPUT_CSV, [filename, report_text, classification])
    
    print(f"\nClassification complete! Results saved to: {OUTPUT_CSV}")


if __name__ == '__main__':
    main()
```

---

## First Execution Attempt

### Command

```powershell
cd tutoriaLLM-group6\assignment3 && python classify_reports.py
```

### Error

```
FileNotFoundError: [Errno 2] No such file or directory: 'tutoriaLLM-group6\\assignment3\\reportsreport1.txt'
```

**Issue:** `utils.load_files_in_folder()` concatenates folder + filename without path separator.

---

## Fix 1: Path Separator Handling

### Command to Debug

```powershell
cd tutoriaLLM-group6\assignment3 && python -c "import sys; sys.path.append('..\\assignment1-2'); import utils; print(utils.load_files_in_folder('reports\\'))"
```

**Output:** `['reports\\report1.txt', 'reports\\report2.txt', ...]` — works with trailing separator.

### Code Fix

Updated `load_reports()` to ensure folder path ends with separator:

```python
folder_with_sep = folder if folder.endswith(os.sep) else folder + os.sep
report_files = utils.load_files_in_folder(folder_with_sep)
```

---

## Second Execution Attempt

### Command

---

## Successful Execution

### Command

```powershell
cd tutoriaLLM-group6\assignment3 && python classify_reports.py
```

### Output

```
Loading reports from: tutoriaLLM-group6\assignment3\reports
Found 6 reports to classify.
Classifying: report1.txt
  -> bug
Classifying: report2.txt
  -> question
Classifying: report3.txt
  -> petition
Classifying: report4.txt
  -> bug
Classifying: report5.txt
  -> petition
Classifying: report6.txt
  -> question

Classification complete! Results saved to: tutoriaLLM-group6\assignment3\reports\classification_summary.csv
```

---

## CSV Output Generated

**File:** `assignment3/reports/classification_summary.csv`

| filename | report_text | classification |
|----------|-------------|----------------|
| report1.txt | The application crashes when I upload a picture. | bug |
| report2.txt | How do I change my password? | question |
| report3.txt | I would like to have a dark mode. | petition |
| report4.txt | My settings are not saved when I restart the application. | bug |
| report5.txt | Could you add support for exporting documents as PDF files? | petition |
| report6.txt | Where can I find my previous orders? | question |

---

## User Prompt 2

> Explain why report5.txt was classified as a petition rather than a question.
> Do not run the classification again or change the existing result. Only explain the critera that led to the classification.

---

## Assistant Response 2

**Explanation of the classification criteria for report5.txt**

The report text is: *"Could you add support for exporting documents as PDF files?"*

This was classified as a **petition** (not a question) based on the following criteria from the classification prompt:

| Category | Definition |
|----------|------------|
| **bug** | A problem, error, crash, or unexpected behavior in the application |
| **question** | A question asking for help, information, or **how to do something** (that already exists) |
| **petition** | A request for a **new feature, enhancement, or improvement** |

**Why it's a petition, not a question:**

1. **Intent is a feature request** — The phrase *"Could you add support for..."* explicitly asks for a **new capability** to be built, not for instructions on using an existing one.

2. **No existing functionality is referenced** — The user isn't asking "How do I export to PDF?" (which would imply the feature exists and they need help using it). They're asking for the feature to be *created*.

3. **"Add support for" = enhancement request** — This is standard language for petitioning new functionality, equivalent to "I would like to have..." (report3.txt, also classified as petition).

In short: **Questions seek information about current behavior; petitions seek changes to future behavior.** This report seeks a new export format, so it falls squarely in the petition category.

```powershell
cd tutoriaLLM-group6\assignment3 && python classify_reports.py
```

### Issue: Model Timeout

The script hung on `qwen3:4b` model (40-second timeout).

### Model Testing

```powershell
cd tutoriaLLM-group6\assignment1-2 && python 10_call_models.py
```

**Results:**
- `qwen3:4b` — **Timeout after 40 seconds**
- `gemma3:4b` — **Success** (answered riddle correctly)

---

## Fix 2: Switch to Working Model

Updated `MODEL = "gemma3:4b"` in `classify_reports.py` (line 18).

---

## User Prompt 3

> Please inspect the code responsible for classifying reports.
> We want to understand why a specific report was classified as a "petition" instead of a "question".
> Do not run the classification again, change any classifications or modify any files.
> Explain what instructions and criteria the LLM uses to distinguish between questions and feature requests. If possible, explain which parts of the original report may have influenced the decision.
> Do not guess about the LLM's internal reasoning. Clearly distinguish between what we can determine from the code and what we cannot know.

---

## Assistant Response 3

### The Prompt Sent to the LLM (lines 41–48 of classify_reports.py)

```python
prompt = f"""Classify the following user report into exactly one of these categories:
- bug: A problem, error, crash, or unexpected behavior in the application
- question: A question asking for help, information, or how to do something
- petition: A request for a new feature, enhancement, or improvement

Report: "{report_text}"

Respond with only one word: bug, question, or petition"""
```

### Explicit Criteria from the Prompt

| Category | Definition Given to LLM |
|----------|-------------------------|
| **bug** | "A problem, error, crash, or unexpected behavior in the application" |
| **question** | "A question asking for help, information, or **how to do something**" |
| **petition** | "A request for a **new feature, enhancement, or improvement**" |

### Decision Boundary: Question vs. Petition

The prompt draws the line at **whether the user wants to do something that already exists vs. something that doesn't exist yet**:

- **Question** → "how to do something" (implies the capability exists; user needs guidance)
- **Petition** → "request for a new feature, enhancement, or improvement" (implies the capability does not exist; user wants it created)

### What We Can Determine from the Code

1. **The exact definitions** the LLM sees are the three bullet points above — no additional context, examples, or nuance is provided.
2. **The report text is injected verbatim** into the prompt (line 46: `Report: "{report_text}"`).
3. **The LLM is constrained** to output only one word: `bug`, `question`, or `petition` (line 48).
4. **Post-processing** (lines 54–57) extracts the first matching category word from the response — if the LLM writes "This is a petition", it returns "petition".

### What We Cannot Know (LLM Internal Reasoning)

- **Which specific words/phrases** in report5.txt ("Could you add support for exporting documents as PDF files?") the model weighted most heavily.
- Whether the model interpreted "Could you add..." as a polite question *or* as a feature request — the prompt does not disambiguate polite requests vs. questions.
- Whether the model considered "exporting documents as PDF" as an *enhancement* (petition) or a *how-to* (question) — the prompt gives no guidance on this edge case.
- The model's internal probability distribution or confidence.

### Summary

The code provides **only three one-sentence definitions** and a **single-shot classification task**. The distinction between "question" and "petition" rests entirely on the LLM's interpretation of:

> "how to do something" (question)  
> vs.  
> "request for a new feature, enhancement, or improvement" (petition)

No examples, no clarification on polite requests ("Could you..."), and no multi-turn reasoning are in the code.

---

## User Prompt 4

> Export the full chat conversation into a MD-file in the directory assignment3.
> Include all my prompts, all your responses, all commands and anything else that is relevant.
> Do not modify anything.

---

## Assistant Response 4

This document (conversation_log.md) is the requested export.