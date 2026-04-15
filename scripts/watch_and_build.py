#!/usr/bin/env python3
import argparse
import subprocess
import time
from pathlib import Path


def snapshot(folder: Path) -> dict[str, float]:
    return {str(p): p.stat().st_mtime for p in folder.glob("*.xlsx")}


def run_build(project_root: Path, month: str) -> int:
    cmd = [
        "python3",
        str(project_root / "scripts" / "build_digest.py"),
        "--month",
        month,
    ]
    return subprocess.call(cmd, cwd=project_root)


def main() -> None:
    parser = argparse.ArgumentParser(description="Автосборка дайджеста при загрузке Excel")
    parser.add_argument("--month", required=True, help="Месяц в формате YYYY-MM")
    parser.add_argument("--interval", type=int, default=5, help="Интервал проверки, сек")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    month_folder = project_root / "input" / args.month
    month_folder.mkdir(parents=True, exist_ok=True)

    print(f"Watching folder: {month_folder}")
    print("Drop new .xlsx files сюда, сборка запустится автоматически.")

    prev = snapshot(month_folder)
    run_build(project_root, args.month)

    while True:
        time.sleep(args.interval)
        cur = snapshot(month_folder)
        if cur != prev:
            print("Изменения обнаружены, обновляю data.json...")
            run_build(project_root, args.month)
            prev = cur


if __name__ == "__main__":
    main()
