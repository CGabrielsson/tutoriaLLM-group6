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
MODEL = "gemma3:4b"  # Using Ollama model available locally (qwen3:4b times out)


def load_reports(folder):
    """Load all report files from the reports folder."""
    # Ensure folder path ends with separator for utils.load_files_in_folder
    folder_with_sep = folder if folder.endswith(os.sep) else folder + os.sep
    report_files = utils.load_files_in_folder(folder_with_sep)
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