import json

import pytest

from pipelines.quality.checks import evaluate, run


@pytest.fixture
def records():
    mail = {
        "message_id": "<1@mail.example>",
        "from": "a@office.example",
        "reply_to": "b@office.example",
        "reported_by": "c@office.example",
        "subject": "Update",
        "body": "See https://site.test/view",
        "urls": ["https://site.test/view"],
        "attachments": [{"sha256": "a" * 64}],
        "received_headers": ["from site.test by mail.example"],
        "reported_at": "2026-12-01T10:00:00Z",
    }
    return (
        [mail],
        [{"message_id": mail["message_id"]}],
        [
            {
                "message_id": mail["message_id"],
                "indicator_type": "domain",
                "indicator_value": "site.test",
            }
        ],
    )


def test_clean(records):
    rows = evaluate(*records)
    assert len(rows) == 8
    assert all(r["status"] == "PASS" and r["failed"] == 0 for r in rows)


@pytest.mark.parametrize(
    "code,change",
    [
        ("DQ01", {"message_id": " "}),
        ("DQ03", {"urls": ["https://"]}),
        ("DQ03", {"urls": ["https://site.test:abc/view"]}),
        ("DQ04", {"attachments": [{"sha256": "g" * 64}]}),
        ("DQ05", {"subject": ""}),
        ("DQ05", {"urls": None}),
        ("DQ06", {"reported_at": "2026-12-02T12:00:00"}),
        ("DQ07", {"from": "a@localhost"}),
        ("DQ07", {"body": "See https://localhost/view"}),
    ],
)
def test_bad_bronze(records, code, change):
    records[0][0].update(change)

    result = next(r for r in evaluate(*records) if r["check_id"] == code)

    assert result["status"] == "FAIL"
    assert result["sample_rows"] == [1]


def test_duplicate_before_silver(records):
    records[0].append(records[0][0].copy())

    assert evaluate(*records)[1]["sample_rows"] == [2]


def test_orphan(records):
    records[2][0]["message_id"] = "missing"

    assert evaluate(*records)[7]["failed"] == 1


def test_invalid_silver_host(records):
    records[2][0]["indicator_value"] = "localhost"

    assert evaluate(*records)[6]["failed"] == 1


def test_report_replaced_on_rerun_and_error(
    tmp_path,
    records,
):
    for relative, rows in zip(
        (
            "bronze/reported_emails.json",
            "silver/parsed_emails.json",
            "silver/indicators.json",
        ),
        records,
        strict=True,
    ):
        path = tmp_path / relative

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_text(
            json.dumps(rows),
            encoding="utf-8",
        )

    output = tmp_path / "quality/results.json"

    # Verify successful execution
    assert run(tmp_path) == 0

    # Verify repeatable execution
    assert run(tmp_path) == 0

    assert len(json.loads(output.read_text())["checks"]) == 8

    # Introduce an orphan indicator
    path.write_text(
        '[{"message_id":"missing","indicator_type":"domain","indicator_value":"x.test"}]'
    )

    assert run(tmp_path) == 1

    assert json.loads(output.read_text())["status"] == "FAIL"

    # Simulate missing input file
    path.unlink()

    assert run(tmp_path) == 2

    assert json.loads(output.read_text())["status"] == "ERROR"
