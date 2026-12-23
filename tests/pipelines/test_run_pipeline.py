import json
from unittest.mock import Mock

import pytest

from pipelines import run_pipeline as rp


def test_pipeline_stage_count():

    stages = rp.build_stages(42)

    assert len(stages) == 9


def test_pipeline_stage_order():

    stages = rp.build_stages(42)

    assert stages[0][0] == ("Synthetic Email Generation")

    assert stages[2][0] == ("Data Quality Validation")

    assert stages[-1][0] == ("Campaign Evaluation")


def test_seed_configuration():

    stages = rp.build_stages(99)

    assert stages[0][2] == ["--seed", "99"]

    assert stages[3][2] == ["--seed", "99"]


def test_successful_stage(monkeypatch):

    mock_run = Mock()

    mock_run.return_value.returncode = 0

    monkeypatch.setattr(
        rp.subprocess,
        "run",
        mock_run,
    )

    result = rp.execute_stage(
        "Test Stage",
        "test.module",
        ["--seed", "42"],
    )

    assert result["status"] == "PASS"

    assert result["exit_code"] == 0

    assert result["duration_seconds"] >= 0


def test_failed_stage(monkeypatch):

    mock_run = Mock()

    mock_run.return_value.returncode = 1

    monkeypatch.setattr(
        rp.subprocess,
        "run",
        mock_run,
    )

    result = rp.execute_stage(
        "Test Stage",
        "test.module",
    )

    assert result["status"] == "FAIL"

    assert result["exit_code"] == 1


@pytest.mark.parametrize(
    "layer,expected_count",
    [
        ("bronze", 1),
        ("silver", 5),
        ("gold", 9),
    ],
)
def test_pipeline_layers(
    layer,
    expected_count,
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        rp,
        "REPORT_DIR",
        tmp_path,
    )

    def successful_stage(
        name,
        module,
        arguments=None,
    ):

        return {
            "stage": name,
            "module": module,
            "status": "PASS",
            "duration_seconds": 0.1,
            "exit_code": 0,
        }

    monkeypatch.setattr(
        rp,
        "execute_stage",
        successful_stage,
    )

    report = rp.run_pipeline(
        seed=42,
        through=layer,
    )

    assert report["status"] == "PASS"

    assert report["completed_stages"] == expected_count

    assert len(report["stages"]) == expected_count

    output = tmp_path / "pipeline_run.json"

    assert output.exists()

    saved_report = json.loads(output.read_text(encoding="utf-8"))

    assert saved_report == report


def test_pipeline_stops_on_failure(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        rp,
        "REPORT_DIR",
        tmp_path,
    )

    def simulated_stage(
        name,
        module,
        arguments=None,
    ):

        failed = name == "Data Quality Validation"

        return {
            "stage": name,
            "module": module,
            "status": "FAIL" if failed else "PASS",
            "duration_seconds": 0.1,
            "exit_code": 1 if failed else 0,
        }

    monkeypatch.setattr(
        rp,
        "execute_stage",
        simulated_stage,
    )

    report = rp.run_pipeline(
        seed=42,
        through="gold",
    )

    assert report["status"] == "FAIL"

    assert report["failed_stage"] == ("Data Quality Validation")

    assert report["completed_stages"] == 2

    assert len(report["stages"]) == 3
