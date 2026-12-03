import re

import pytest

import app as marks_app


SUBJECT_KEYS = ("python", "c", "dsa")


@pytest.fixture
def client():
    marks_app.app.config.update(TESTING=True)
    return marks_app.app.test_client()


def valid_form(**overrides):
    form = {"name": "Ada Lovelace", "python": "80", "c": "75", "dsa": "90"}
    form.update(overrides)
    return form


def invalid_state(response, field):
    match = re.search(
        rf'<input id="{field}"[^>]*aria-invalid="(true|false)"',
        response.get_data(as_text=True),
    )
    assert match is not None
    return match.group(1)


def test_homepage_get(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"MARKS / LAB" in response.data
    assert b"Build your result" in response.data
    assert [invalid_state(response, field) for field in ("name", *SUBJECT_KEYS)] == [
        "false",
        "false",
        "false",
        "false",
    ]


def test_pass_result_calculation_and_report(client):
    response = client.post("/", data=valid_form())

    assert response.status_code == 200
    assert b"PASS" in response.data
    assert b"245" in response.data
    assert b"81.7" in response.data
    assert b"81.7 / 100" in response.data


def test_one_subject_below_pass_mark_fails_even_with_high_average(client):
    response = client.post("/", data=valid_form(python="100", c="100", dsa="34"))

    assert b"NEEDS ATTENTION" in response.data
    assert b"78.0 / 100" in response.data
    assert b"BELOW THRESHOLD" in response.data


def test_exactly_pass_mark_in_every_subject_passes(client):
    response = client.post("/", data=valid_form(python="35", c="35", dsa="35"))

    assert b"PASS" in response.data
    assert b"105" in response.data
    assert b"35.0 / 100" in response.data


def test_zero_and_maximum_marks_are_valid(client):
    response = client.post("/", data=valid_form(python="0", c="100", dsa="100"))

    assert response.status_code == 200
    assert b"NEEDS ATTENTION" in response.data
    assert b"200" in response.data


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("name", "", b"Please enter the student&#39;s name."),
        ("python", "", b"Enter marks for Python."),
        ("c", "75.5", b"C Programming marks must be a whole number"),
        ("dsa", "not-a-number", b"Data Structures &amp; Algorithms marks must be a whole number"),
        ("python", "-1", b"Python marks must be a whole number from 0 to 100."),
        ("c", "101", b"C Programming marks must be between 0 and 100."),
        ("dsa", "9" * 5000, b"Data Structures &amp; Algorithms marks must be a whole number"),
    ],
)
def test_invalid_submission_shows_user_friendly_error(client, field, value, message):
    response = client.post("/", data=valid_form(**{field: value}))

    assert response.status_code == 200
    assert message in response.data


def test_whitespace_only_name_is_rejected(client):
    response = client.post("/", data=valid_form(name=" \t "))

    assert b"Please enter the student&#39;s name." in response.data
    assert invalid_state(response, "name") == "true"


def test_name_over_80_characters_is_rejected(client):
    too_long = "A" * 81
    response = client.post("/", data=valid_form(name=too_long))

    assert b"Student name must be 80 characters or fewer." in response.data
    assert f'value="{too_long}"'.encode() in response.data
    assert invalid_state(response, "name") == "true"


@pytest.mark.parametrize("missing", SUBJECT_KEYS)
def test_each_subject_is_required(client, missing):
    response = client.post("/", data=valid_form(**{missing: ""}))

    assert response.status_code == 200
    assert b"Enter marks for " in response.data


def test_values_are_preserved_after_validation_error(client):
    response = client.post(
        "/", data=valid_form(name="  Ada  ", python="88", c="1.5", dsa="99")
    )

    assert b'value="  Ada  "' in response.data
    assert b'value="88"' in response.data
    assert b'value="1.5"' in response.data
    assert b'value="99"' in response.data
    assert invalid_state(response, "c") == "true"


def test_missing_mark_is_marked_invalid_after_server_validation(client):
    response = client.post("/", data=valid_form(python="", c="75", dsa="90"))

    assert invalid_state(response, "python") == "true"
    assert invalid_state(response, "c") == "false"
    assert invalid_state(response, "dsa") == "false"


def test_invalid_nonempty_mark_is_marked_invalid(client):
    response = client.post("/", data=valid_form(c="1.5"))

    assert invalid_state(response, "c") == "true"


def test_html_in_name_is_escaped_in_form_and_result(client):
    name = '<script>alert("x")</script>'
    response = client.post("/", data=valid_form(name=name))

    assert response.status_code == 200
    assert b'<script>alert("x")</script>' not in response.data
    assert b"&lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt;" in response.data


def test_validation_and_calculation_functions():
    assert marks_app.validate_name("  Grace Hopper  ") == "Grace Hopper"
    assert marks_app.parse_marks({"python": "0", "c": "35", "dsa": "100"}) == {
        "python": 0,
        "c": 35,
        "dsa": 100,
    }

    result = marks_app.calculate_result({"python": 80, "c": 75, "dsa": 90})

    assert result["total"] == 245
    assert result["average"] == pytest.approx(245 / 3)
    assert result["percentage"] == pytest.approx(245 / 300 * 100)
    assert result["passed"] is True
    assert [subject["label"] for subject in result["subjects"]] == [
        "Python",
        "C Programming",
        "Data Structures & Algorithms",
    ]


def test_application_does_not_persist_submitted_results(client, tmp_path, monkeypatch):
    monkeypatch.setattr(marks_app.app, "instance_path", str(tmp_path))

    response = client.post("/", data=valid_form())

    assert response.status_code == 200
    assert list(tmp_path.iterdir()) == []
