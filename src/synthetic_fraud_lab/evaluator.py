"""A transparent reference rule set and an evaluator for labeled cases.

The rules are intentionally simple thresholds over observable signals, so
anyone can read *why* a case was flagged. They exist to demonstrate how to
measure a detector on the synthetic lab data (precision, recall, per-
typology recall) — not as a production fraud system. Performance on
synthetic data says nothing about performance on real traffic.
"""

from __future__ import annotations

from dataclasses import dataclass

from .generator import Case

DEFAULT_THRESHOLD = 50


@dataclass(frozen=True)
class Verdict:
    flagged: bool
    score: int
    reasons: tuple[str, ...]


def score_case(case: Case) -> Verdict:
    """Score one case 0-100 with named, auditable reasons."""
    score = 0
    reasons: list[str] = []

    def add(points: int, reason: str) -> None:
        nonlocal score
        score += points
        reasons.append(f"+{points} {reason}")

    if case.document_signal == "suspected_forgery":
        add(45, "documento com suspeita de forja")
    elif case.document_signal == "inconsistent_fields":
        add(20, "documento com campos inconsistentes")

    if case.liveness_signal == "suspected_synthetic_media":
        add(40, "prova de vida com sinal de mídia sintética")
    elif case.liveness_signal == "inconclusive":
        add(15, "prova de vida inconclusiva")

    if case.device_shared_accounts >= 3:
        add(25, f"dispositivo em {case.device_shared_accounts} outras contas")
    elif case.device_shared_accounts == 2:
        add(10, "dispositivo em 2 outras contas")

    if case.ip_shared_accounts >= 4:
        add(15, f"IP em {case.ip_shared_accounts} outras contas")

    if case.small_amount_attempts >= 4:
        add(35, f"{case.small_amount_attempts} tentativas de valor mínimo (teste de cartão)")
    if case.attempts_last_hour >= 8:
        add(15, f"{case.attempts_last_hour} tentativas na última hora")

    if case.device_changed_recently and case.password_reset_recently:
        add(30, "troca de dispositivo + redefinição de senha recentes (tomada de conta)")
    elif case.device_changed_recently or case.password_reset_recently:
        add(8, "troca de dispositivo ou redefinição de senha recente")

    if (0 <= case.deposit_to_withdrawal_minutes <= 240
            and case.account_age_days <= 60):
        add(25, "depósito e saque rápidos em conta nova (possível mula)")

    if case.bonus_claims_last_30d >= 3 and case.device_shared_accounts >= 2:
        add(25, "bônus repetidos com dispositivo compartilhado (multi-conta)")

    if case.account_age_days <= 7 and 4 <= case.hour_of_day < 8:
        add(10, "conta nova ativa entre 4h e 8h")

    score = min(score, 100)
    return Verdict(flagged=score >= DEFAULT_THRESHOLD, score=score,
                   reasons=tuple(reasons))


def evaluate(cases: list[Case], threshold: int = DEFAULT_THRESHOLD) -> dict:
    """Confusion matrix and metrics of the reference rules on labeled cases."""
    tp = fp = tn = fn = 0
    per_typology: dict[str, dict[str, int]] = {}
    for case in cases:
        flagged = score_case(case).score >= threshold
        is_fraud = case.label == "fraud"
        if flagged and is_fraud:
            tp += 1
        elif flagged:
            fp += 1
        elif is_fraud:
            fn += 1
        else:
            tn += 1
        bucket = per_typology.setdefault(case.typology, {"total": 0, "flagged": 0})
        bucket["total"] += 1
        bucket["flagged"] += int(flagged)

    def ratio(num: int, den: int) -> float:
        return round(num / den, 4) if den else 0.0

    precision = ratio(tp, tp + fp)
    recall = ratio(tp, tp + fn)
    f1 = round(2 * precision * recall / (precision + recall), 4) \
        if (precision + recall) else 0.0
    return {
        "threshold": threshold,
        "total": len(cases),
        "confusion": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": ratio(tp + tn, len(cases)),
        "false_positive_rate": ratio(fp, fp + tn),
        "per_typology_flag_rate": {
            name: {"total": b["total"], "flagged": b["flagged"],
                   "rate": ratio(b["flagged"], b["total"])}
            for name, b in sorted(per_typology.items())
        },
    }
