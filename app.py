import re

from flask import Flask, render_template, request

app = Flask(__name__)
PASS_MARK = 35
MAX_MARK = 100
SUBJECTS = (("python", "Python", "PY"), ("c", "C Programming", "C"), ("dsa", "Data Structures & Algorithms", "DSA"))
MAX_TOTAL = len(SUBJECTS) * MAX_MARK
MAX_NAME_LENGTH = 80


class InputValidationError(ValueError):
    def __init__(self, message, field):
        super().__init__(message)
        self.field = field


def validate_name(value):
    name = value.strip() if isinstance(value, str) else ""
    if not name:
        raise InputValidationError("Please enter the student's name.", "name")
    if not isinstance(value, str) or len(value) > MAX_NAME_LENGTH:
        raise InputValidationError(
            f"Student name must be {MAX_NAME_LENGTH} characters or fewer.", "name"
        )
    return name


def parse_marks(form_values):
    marks = {}
    for key, label, _ in SUBJECTS:
        raw = form_values.get(key, "")
        raw = raw.strip() if isinstance(raw, str) else ""
        if not raw:
            raise InputValidationError(f"Enter marks for {label}.", key)
        if re.fullmatch(r"[0-9]+", raw) is None:
            raise InputValidationError(
                f"{label} marks must be a whole number from 0 to {MAX_MARK}.", key
            )
        try:
            value = int(raw)
        except ValueError:
            raise InputValidationError(
                f"{label} marks must be a whole number from 0 to {MAX_MARK}.", key
            ) from None
        if not 0 <= value <= MAX_MARK:
            raise InputValidationError(
                f"{label} marks must be between 0 and {MAX_MARK}.", key
            )
        marks[key] = value
    return marks


def calculate_result(marks):
    total = sum(marks.values())
    passed_all = all(score >= PASS_MARK for score in marks.values())
    return {
        "status": "PASS" if passed_all else "NEEDS ATTENTION",
        "passed": passed_all,
        "total": total,
        "percentage": total / MAX_TOTAL * 100,
        "average": total / len(SUBJECTS),
        "subjects": [
            {
                "label": label,
                "short": short,
                "marks": marks[key],
                "passed": marks[key] >= PASS_MARK,
                "percent": marks[key] / MAX_MARK * 100,
            }
            for key, label, short in SUBJECTS
        ],
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    name = ""
    marks = {key: "" for key, _, _ in SUBJECTS}
    error = None
    error_field = None

    if request.method == "POST":
        submitted_name = request.form.get("name", "")
        name = submitted_name
        marks = {key: request.form.get(key, "") for key, _, _ in SUBJECTS}
        try:
            name = validate_name(name)
            marks = parse_marks(marks)
            result = calculate_result(marks)
        except InputValidationError as exc:
            name = submitted_name
            error = str(exc)
            error_field = exc.field

    return render_template("index.html", name=name, marks=marks, result=result,
                           error=error, error_field=error_field,
                           pass_mark=PASS_MARK, max_mark=MAX_MARK,
                           max_total=MAX_TOTAL, subject_count=len(SUBJECTS),
                           max_name_length=MAX_NAME_LENGTH)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
