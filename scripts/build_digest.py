#!/usr/bin/env python3
import argparse
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


@dataclass
class MetricSpec:
    id: str
    label: str
    file_contains: str
    sheet: str
    cell: str
    type: str


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def find_source_file(folder: Path, needle: str) -> Path | None:
    candidates = sorted(
        [p for p in folder.glob("*.xlsx") if needle.lower() in p.name.lower()],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None


def normalize_value(raw: Any, metric_type: str) -> float | str | None:
    if raw is None:
        return None
    if metric_type in {"number", "percent", "currency"}:
        try:
            return float(raw)
        except (ValueError, TypeError):
            return None
    return str(raw)


def format_value(value: float | str | None, metric_type: str) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, str):
        return value
    if metric_type == "percent":
        return f"{value:.2%}"
    if metric_type == "currency":
        return f"{value:,.0f} ₽".replace(",", " ")
    return f"{value:,.0f}".replace(",", " ")


def load_metric_value(file_path: Path, sheet: str, cell: str) -> Any:
    wb = load_workbook(file_path, data_only=True, read_only=True)
    if sheet not in wb.sheetnames:
        wb.close()
        raise ValueError(f"Лист '{sheet}' не найден в {file_path.name}")
    ws = wb[sheet]
    value = ws[cell].value
    wb.close()
    return value


def build_data(month: str, month_folder: Path, config_path: Path) -> dict[str, Any]:
    cfg = read_json(config_path)
    specs = [MetricSpec(**item) for item in cfg.get("metrics", [])]

    metrics: list[dict[str, Any]] = []
    missing: list[str] = []

    for spec in specs:
        source_file = find_source_file(month_folder, spec.file_contains)
        if source_file is None:
            missing.append(f"{spec.id}: файл с частью имени '{spec.file_contains}' не найден")
            metrics.append(
                {
                    "id": spec.id,
                    "label": spec.label,
                    "type": spec.type,
                    "value": None,
                    "displayValue": "n/a",
                    "source": None,
                }
            )
            continue

        raw = load_metric_value(source_file, spec.sheet, spec.cell)
        value = normalize_value(raw, spec.type)
        metrics.append(
            {
                "id": spec.id,
                "label": spec.label,
                "type": spec.type,
                "value": value,
                "displayValue": format_value(value, spec.type),
                "source": {
                    "file": source_file.name,
                    "sheet": spec.sheet,
                    "cell": spec.cell,
                },
            }
        )

    slides = [
        {
            "id": "overview",
            "title": f"Дайджест дилеров - {month}",
            "items": [m["id"] for m in metrics[:2]],
        },
        {
            "id": "efficiency",
            "title": "Эффективность",
            "items": ["conversion_rate"],
        },
        {
            "id": "finance",
            "title": "Финансовые показатели",
            "items": ["revenue_total"],
        },
    ]

    return {
        "month": month,
        "generatedAt": now_iso(),
        "inputFolder": str(month_folder),
        "missingSources": missing,
        "metrics": metrics,
        "slides": slides,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Сборка дайджеста из Excel-файлов")
    parser.add_argument("--month", required=True, help="Месяц в формате YYYY-MM")
    parser.add_argument("--input-root", default="input", help="Корневая папка с Excel")
    parser.add_argument("--config", default="templates/metrics_map.json", help="Конфиг метрик")
    parser.add_argument("--output", default="dist/data.json", help="Путь для выходного JSON")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    month_folder = project_root / args.input_root / args.month
    config_path = project_root / args.config
    output_path = project_root / args.output

    if not month_folder.exists():
        raise FileNotFoundError(f"Папка с Excel не найдена: {month_folder}")
    if not config_path.exists():
        raise FileNotFoundError(f"Конфиг не найден: {config_path}")

    payload = build_data(args.month, month_folder, config_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"OK: data file updated -> {output_path}")
    if payload["missingSources"]:
        print("WARN: отсутствуют источники для метрик:")
        for line in payload["missingSources"]:
            print(f" - {line}")


if __name__ == "__main__":
    main()
