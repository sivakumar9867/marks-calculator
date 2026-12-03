# MARKS / LAB — Result Studio

MARKS / LAB — Result Studio is a small Flask marks calculator developed during the APSSDC Python internship. Its dark, editorial interface turns marks for three fixed subjects into a clear, printable result report.

## Features

- Enter a student name and marks for Python, C Programming, and Data Structures & Algorithms.
- See a live total, average, and per-subject progress indicators.
- Validate required inputs and whole-number marks in both the browser and Flask server.
- View total marks, average, percentage, each subject's pass status, and a final result.
- Print a clean result report using the browser's print function.
- Use a responsive interface with keyboard focus indicators and reduced-motion support.

## Subjects and calculation rules

| Rule | Calculation |
|---|---|
| Subjects | Python, C Programming, Data Structures & Algorithms |
| Maximum per subject | 100 marks |
| Minimum passing mark | 35 marks per subject |
| Maximum total | 300 marks |
| Total | Sum of all three subject marks |
| Average | Total divided by 3 |
| Percentage | Total divided by 300, multiplied by 100 |
| Input | Whole-number marks from 0 through 100; student name is required and limited to 80 characters |

A result is **PASS** only when every subject has at least 35 marks. If any subject is below 35, the result is **NEEDS ATTENTION**, even if the overall average is high.

## Screenshots

The original project screenshots are included unchanged:

### Marks entry
![MARKS / LAB marks entry screen](assets/screenshots/marks-lab-home.jpg)

### Passing report
![MARKS / LAB passing report](assets/screenshots/marks-lab-pass-report.jpg)

### Needs-attention report
![MARKS / LAB needs-attention report](assets/screenshots/marks-lab-attention-report.jpg)

## Technology

- Python 3.10+
- Flask
- HTML, CSS, and vanilla JavaScript
- pytest for automated tests

## Application workflow

1. Enter a student name and marks for each of the three subjects.
2. The browser updates live calculations only while every mark is a valid whole number from 0 to 100.
3. Flask validates the submitted values independently and calculates total, average, percentage, and subject results.
4. The report shows PASS or NEEDS ATTENTION according to the per-subject pass threshold. Use the print button to print it.

## Installation and local execution

Clone the repository and enter its folder:

```bash
git clone https://github.com/sivakumar9867/marks-calculator.git
cd marks-calculator
```

Create and activate a virtual environment:

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the application dependencies and start Flask:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## Tests

Install development dependencies and run the complete pytest suite:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

GitHub Actions runs this test command on pushes and pull requests with Python 3.10, 3.11, and 3.12.

## Project structure

```text
marks-calculator/
├── app.py
├── requirements.txt
├── requirements-dev.txt
├── tests/
│   └── test_app.py
├── templates/
│   └── index.html
├── static/
│   ├── accessibility.css
│   ├── app.js
│   └── style.css
├── assets/
│   └── screenshots/
│       ├── marks-lab-home.jpg
│       ├── marks-lab-pass-report.jpg
│       └── marks-lab-attention-report.jpg
└── .github/
    └── workflows/
        └── tests.yml
```

## Privacy and disclaimer

Student names and marks are used only to validate and calculate the report for the current request. The application does not save student data to files, a database, logs, or external services.

Reports are generated from user-entered values and are **not official academic marksheets**.
