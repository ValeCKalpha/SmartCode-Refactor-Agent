from __future__ import annotations

import argparse
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from src.agent.engine import RefactorEngine
from src.agent.engine import EngineError
from src.utils.diff_parser import parse_git_diff


class CliInput(BaseModel):
    path: str | None = Field(default=None, description="Local source path")
    diff: str | None = Field(default=None, description="Raw git diff content")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="smartcode",
        description="SmartCode-Refactor-Agent CLI",
    )
    parser.add_argument("--path", type=str, help="本地代码路径")
    parser.add_argument("--diff", type=str, help="Git Diff 字符串")
    parser.add_argument("--stream", action="store_true", help="启用流式处理输出")
    return parser


def run(path: str | None, diff: str | None, stream: bool = False) -> str:
    if not path and not diff:
        raise ValueError("必须提供 --path 或 --diff 其中一个参数。")

    prompt_dir = Path(__file__).resolve().parent / "src" / "prompts"
    engine = RefactorEngine(prompt_dir=prompt_dir)

    if path:
        source = Path(path)
        if not source.exists():
            raise FileNotFoundError(f"路径不存在: {source}")
        try:
            if source.is_file():
                payload = source.read_text(encoding="utf-8")
            else:
                chunks: list[str] = []
                for file_path in list(source.rglob("*.py"))[:20]:
                    chunks.append(file_path.read_text(encoding="utf-8")[:2000])
                payload = "\n\n".join(chunks)
        except OSError as exc:
            raise ValueError(f"读取输入路径失败: {exc}") from exc
    else:
        payload = parse_git_diff(diff or "")

    if stream:
        for event in engine.stream(payload):
            print(f"[STREAM] {event['stage']}: {event['message']}")
    review, patch = engine.run(payload)
    return f"{review.model_dump_json(indent=2)}\n\n---PATCH---\n{patch}"


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        payload = CliInput(path=args.path, diff=args.diff)
        output = run(payload.path, payload.diff, stream=args.stream)
        print(output)
    except (ValidationError, ValueError, FileNotFoundError, EngineError) as exc:
        print(f"[ERROR] {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
