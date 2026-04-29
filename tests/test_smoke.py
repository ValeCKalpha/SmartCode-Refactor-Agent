from main import run
from pathlib import Path

from src.agent.engine import RefactorEngine
from src.utils.diff_parser import parse_git_diff
from src.utils.token_counter import estimate_tokens


def test_parse_git_diff_empty():
    assert parse_git_diff("") == "EMPTY_DIFF"


def test_estimate_tokens_non_empty():
    assert estimate_tokens("hello world") > 0


def test_run_with_diff():
    out = run(path=None, diff="diff --git a/a.py b/a.py")
    assert "---PATCH---" in out
    assert '"issues"' in out


def test_engine_stream_pipeline():
    prompt_dir = Path(__file__).resolve().parent.parent / "src" / "prompts"
    engine = RefactorEngine(prompt_dir=prompt_dir)
    events = list(engine.stream("def calc(a,b):\n    return a+b"))
    stages = [event["stage"] for event in events]
    assert "review" in stages
    assert "refactor" in stages
