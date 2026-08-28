from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def run_self_test(script: str) -> None:
    completed = subprocess.run(
        [sys.executable, str(ROOT / script), "--self-test"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert "SELF_TEST_OK" in completed.stdout


def test_provider_bridge():
    run_self_test("codex_provider_switch_bridge.py")


def test_provider_catalog_sync():
    run_self_test("provider_catalog_sync.py")


def test_history_recovery():
    run_self_test("codex_history_recovery.py")
