"""Command-line interface: generate, evaluate, scenario, explain."""

from __future__ import annotations

import argparse
import json
import sys

from .evaluator import evaluate, score_case
from .generator import distribution_summary, generate
from .io import cases_to_csv, cases_to_json, read_cases, write_cases
from .scenarios import SCENARIOS, scenario_cases


def _print_json(payload) -> None:
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def _cmd_generate(args) -> int:
    cases = generate(args.n, seed=args.seed, fraud_rate=args.fraud_rate)
    if args.out:
        write_cases(cases, args.out, fmt=args.format)
        _print_json({"written": args.out, **distribution_summary(cases)})
    elif args.format == "csv":
        sys.stdout.write(cases_to_csv(cases))
    else:
        sys.stdout.write(cases_to_json(cases))
    return 0


def _cmd_evaluate(args) -> int:
    if args.input:
        cases = read_cases(args.input)
    else:
        cases = generate(args.n, seed=args.seed, fraud_rate=args.fraud_rate)
    report = evaluate(cases, threshold=args.threshold)
    report["dataset"] = distribution_summary(cases)
    _print_json(report)
    return 0


def _cmd_scenario(args) -> int:
    if args.list or not args.slug:
        for scenario in SCENARIOS.values():
            print(f"{scenario.slug}\t{scenario.title_pt}")
        return 0
    scenario = SCENARIOS.get(args.slug)
    if scenario is None:
        print(f"cenário desconhecido: {args.slug}", file=sys.stderr)
        return 2
    cases = scenario_cases(args.slug, n=args.n, seed=args.seed)
    if args.out:
        write_cases(cases, args.out)
    _print_json({
        "scenario": scenario.slug,
        "title": scenario.title_pt,
        "description": scenario.description_pt,
        "observable_signals": list(scenario.observable_signals_pt),
        "defensive_controls": list(scenario.defensive_controls_pt),
        "source": scenario.source,
        "dataset": distribution_summary(cases),
        "reference_rules_evaluation": evaluate(cases),
        **({"written": args.out} if args.out else {}),
    })
    return 0


def _cmd_explain(args) -> int:
    cases = read_cases(args.input)
    shown = 0
    for case in cases:
        verdict = score_case(case)
        if args.only_flagged and not verdict.flagged:
            continue
        print(f"{case.case_id} label={case.label} typology={case.typology} "
              f"score={verdict.score} flagged={verdict.flagged}")
        for reason in verdict.reasons:
            print(f"    {reason}")
        shown += 1
        if shown >= args.limit:
            break
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="synthetic-fraud-lab",
        description="Laboratório de casos sintéticos de fraude para testar "
                    "regras de detecção sem nenhum dado real.")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="gerar casos rotulados (JSON/CSV)")
    gen.add_argument("--n", type=int, default=1000)
    gen.add_argument("--seed", type=int, default=42)
    gen.add_argument("--fraud-rate", type=float, default=0.30)
    gen.add_argument("--format", choices=["json", "csv"], default="json")
    gen.add_argument("--out", help="arquivo de saída (.json ou .csv); "
                                   "sem isto, imprime no terminal")
    gen.set_defaults(func=_cmd_generate)

    ev = sub.add_parser("evaluate", help="medir as regras de referência")
    ev.add_argument("--input", help="arquivo .json/.csv de casos; sem isto, gera")
    ev.add_argument("--n", type=int, default=5000)
    ev.add_argument("--seed", type=int, default=42)
    ev.add_argument("--fraud-rate", type=float, default=0.30)
    ev.add_argument("--threshold", type=int, default=50)
    ev.set_defaults(func=_cmd_evaluate)

    sc = sub.add_parser("scenario", help="cenários defensivos documentados")
    sc.add_argument("slug", nargs="?", help="slug do cenário (veja --list)")
    sc.add_argument("--list", action="store_true")
    sc.add_argument("--n", type=int, default=1000)
    sc.add_argument("--seed", type=int, default=7)
    sc.add_argument("--out", help="salvar os casos do cenário (.json/.csv)")
    sc.set_defaults(func=_cmd_scenario)

    ex = sub.add_parser("explain", help="explicar o score caso a caso")
    ex.add_argument("--input", required=True)
    ex.add_argument("--limit", type=int, default=10)
    ex.add_argument("--only-flagged", action="store_true")
    ex.set_defaults(func=_cmd_explain)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
