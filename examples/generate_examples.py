"""Regenerate the versioned example files (deterministic, seed 42)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from synthetic_fraud_lab.evaluator import evaluate  # noqa: E402
from synthetic_fraud_lab.generator import distribution_summary, generate  # noqa: E402
from synthetic_fraud_lab.io import write_cases  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    cases = generate(120, seed=42, fraud_rate=0.35)
    write_cases(cases, HERE / "cases.json")
    write_cases(cases, HERE / "cases.csv")

    big = generate(20000, seed=42, fraud_rate=0.30)
    report = evaluate(big)
    lines = [
        "# Relatório de avaliação de exemplo (dados sintéticos)",
        "",
        "Gerado por `examples/generate_examples.py` com seed 42: 20.000 casos",
        "sintéticos, 30% de fraude (sobreamostragem de laboratório — a taxa",
        "real reportada é de ~2,2% das verificações). Mede as regras de",
        "referência transparentes de `evaluator.py`. Desempenho em dado",
        "sintético não prevê desempenho em tráfego real.",
        "",
        "## Distribuição do conjunto",
        "",
        "```json",
        json.dumps(distribution_summary(big), indent=2, ensure_ascii=False),
        "```",
        "",
        "## Métricas das regras de referência (limiar 50)",
        "",
        "```json",
        json.dumps(report, indent=2, ensure_ascii=False),
        "```",
        "",
    ]
    (HERE / "evaluation-report.md").write_text("\n".join(lines), encoding="utf-8")
    print("examples regenerated:", distribution_summary(cases))


if __name__ == "__main__":
    main()
