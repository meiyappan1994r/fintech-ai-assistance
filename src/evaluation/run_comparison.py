"""Run the same evaluation questions through LangGraph, CrewAI and Agno."""
from __future__ import annotations

import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def python_for(env_name: str) -> Path:
    if os.name == "nt":
        return ROOT / env_name / "Scripts" / "python.exe"
    return ROOT / env_name / "bin" / "python"


def main() -> None:
    questions_path = ROOT / "src" / "evaluation" / "questions.json"

    if not questions_path.exists():
        raise FileNotFoundError(f"Evaluation questions not found: {questions_path}")

    questions = json.loads(questions_path.read_text(encoding="utf-8"))

    frameworks = {
        "langgraph": (".venv", "-m", "src.implementations.langgraph.run"),
        "crewai": (".venv-crewai", "-m", "src.implementations.crewai.run"),
        "agno": (".venv-agno", "-m", "src.implementations.agno.team"),
    }

    results = []

    for item in questions:
        for name, (env_name, *entry) in frameworks.items():
            executable = python_for(env_name)

            if not executable.exists():
                results.append({
                    "framework": name,
                    "question": item["question"],
                    "role": item["role"],
                    "expected_source": item.get("expected_source"),
                    "return_code": -1,
                    "elapsed_seconds": 0,
                    "stdout": "",
                    "stderr": f"Python executable not found: {executable}",
                })
                continue

            command = [
                str(executable),
                *entry,
                item["question"],
                "--role",
                item["role"],
            ]

            print(f"\nRunning {name}: {item['question']}")
            started = time.perf_counter()

            try:
                completed = subprocess.run(
                    command,
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    timeout=240,
                    env={**os.environ, "PYTHONPATH": str(ROOT)},
                )

                results.append({
                    "framework": name,
                    "question": item["question"],
                    "role": item["role"],
                    "expected_source": item.get("expected_source"),
                    "return_code": completed.returncode,
                    "elapsed_seconds": round(time.perf_counter() - started, 3),
                    "stdout": completed.stdout.strip(),
                    "stderr": completed.stderr.strip(),
                })

                print(f"Return code: {completed.returncode}")

            except Exception as exc:
                results.append({
                    "framework": name,
                    "question": item["question"],
                    "role": item["role"],
                    "expected_source": item.get("expected_source"),
                    "return_code": -1,
                    "elapsed_seconds": round(time.perf_counter() - started, 3),
                    "stdout": "",
                    "stderr": str(exc),
                })
                print(f"Error: {exc}")

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "note": (
            "Raw execution results only. Answer correctness, access control "
            "and citation quality must be assessed separately."
        ),
        "results": results,
    }

    output_dir = ROOT / "reports"
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "framework_comparison.json"
    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    successful = sum(r["return_code"] == 0 for r in results)

    print("\n----------------------------------------")
    print(f"Total framework runs: {len(results)}")
    print(f"Successful process exits: {successful}/{len(results)}")
    print(f"Report saved to: {output_path}")
    print("----------------------------------------")


if __name__ == "__main__":
    main()
