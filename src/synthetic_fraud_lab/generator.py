"""Deterministic generator of synthetic, labeled fraud-detection cases.

Every record is invented by this module from documented typologies and
defensive signals. No real person, document, account or transaction is
represented, and nothing here describes how to commit fraud: typologies are
modeled only as *observable signal patterns* a defender might see, paired
with the controls that would flag them (see scenarios.py).

Generation parameters (typology mix, attack hours, journey stages) are
inspired by the public shares in Sumsub's Identity Fraud Reports 2024 and
2025-2026 and the iGaming report 2025. They are illustrative lab
parameters, not calibrated estimates of any real population. In
particular the default fraud rate (30%) deliberately oversamples fraud so
detectors can be evaluated; the reports put real identity-fraud rates at
roughly 2.2% of verifications (2025).
"""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass

SECTORS = (
    "online_media_dating",
    "financial_services",
    "crypto",
    "professional_services",
    "video_games",
    "igaming",
)

REGIONS = ("latin_america", "europe", "north_america", "apac", "mena", "africa")

DOCUMENT_TYPES = ("national_id", "passport", "drivers_license", "none_document_free")

JOURNEY_STAGES = ("onboarding", "deposit", "withdrawal", "account_activity")

# Relative weights among fraud cases. Anchored loosely on the public
# first-party / third-party shares in the Sumsub Identity Fraud Report
# 2025-2026 (synthetic identity 21% of first-party fraud, deepfakes 11%,
# money mules 11%; identity theft 28% of third-party, account takeover
# 19%, card testing 17%) plus bonus abuse from the iGaming report 2025
# (cited by 63.8% of operators). Normalized at generation time; treat as
# lab parameters, not measurements.
TYPOLOGY_WEIGHTS = {
    "synthetic_identity": 21,
    "identity_theft_document_forgery": 20,
    "account_takeover": 19,
    "card_testing": 14,
    "deepfake_liveness": 11,
    "money_mule": 11,
    "bonus_abuse_multiaccount": 10,
}

LEGITIMATE = "legitimate"


@dataclass(frozen=True)
class Case:
    """One synthetic verification/transaction event with a known label."""

    case_id: str
    label: str  # "legitimate" or "fraud"
    typology: str  # LEGITIMATE or a key of TYPOLOGY_WEIGHTS
    sector: str
    region: str
    journey_stage: str
    hour_of_day: int  # 0-23, local time of the event
    account_age_days: int
    attempts_last_hour: int
    device_shared_accounts: int  # other accounts seen on same device
    ip_shared_accounts: int  # other accounts seen from same IP
    document_type: str
    document_signal: str  # none | inconsistent_fields | suspected_forgery
    liveness_signal: str  # pass | inconclusive | suspected_synthetic_media
    device_changed_recently: bool
    password_reset_recently: bool
    small_amount_attempts: int  # tiny-value attempts (card-testing signal)
    deposit_to_withdrawal_minutes: int  # -1 when not applicable
    bonus_claims_last_30d: int
    amount: float  # synthetic amount in generic currency units
    round_amount: bool

    def to_dict(self) -> dict:
        return asdict(self)


FIELD_TYPES = {
    "case_id": str,
    "label": str,
    "typology": str,
    "sector": str,
    "region": str,
    "journey_stage": str,
    "hour_of_day": int,
    "account_age_days": int,
    "attempts_last_hour": int,
    "device_shared_accounts": int,
    "ip_shared_accounts": int,
    "document_type": str,
    "document_signal": str,
    "liveness_signal": str,
    "device_changed_recently": bool,
    "password_reset_recently": bool,
    "small_amount_attempts": int,
    "deposit_to_withdrawal_minutes": int,
    "bonus_claims_last_30d": int,
    "amount": float,
    "round_amount": bool,
}


def _choice(rng: random.Random, options, weights=None):
    return rng.choices(list(options), weights=weights, k=1)[0]


def _legitimate(rng: random.Random, case_id: str) -> Case:
    return Case(
        case_id=case_id,
        label=LEGITIMATE,
        typology=LEGITIMATE,
        sector=_choice(rng, SECTORS, [10, 30, 15, 15, 10, 20]),
        region=_choice(rng, REGIONS, [25, 25, 20, 15, 7, 8]),
        journey_stage=_choice(rng, JOURNEY_STAGES, [35, 25, 15, 25]),
        # Legitimate users cluster in waking hours; iGaming report notes
        # registrations around 18h for legitimate players.
        hour_of_day=_choice(rng, range(24), [1, 1, 1, 1, 1, 2, 3, 5, 6, 6, 6, 6,
                                              6, 6, 6, 6, 6, 7, 9, 9, 8, 6, 4, 2]),
        account_age_days=int(rng.expovariate(1 / 400)) + rng.randint(0, 30),
        attempts_last_hour=_choice(rng, [1, 2, 3, 4, 6], [70, 18, 8, 3, 1]),
        device_shared_accounts=_choice(rng, [0, 1, 2], [88, 10, 2]),
        ip_shared_accounts=_choice(rng, [0, 1, 2, 3], [80, 14, 4, 2]),
        document_type=_choice(rng, DOCUMENT_TYPES, [55, 20, 15, 10]),
        document_signal=_choice(rng, ["none", "inconsistent_fields"], [97, 3]),
        liveness_signal=_choice(rng, ["pass", "inconclusive"], [96, 4]),
        device_changed_recently=rng.random() < 0.05,
        password_reset_recently=rng.random() < 0.04,
        small_amount_attempts=_choice(rng, [0, 1], [97, 3]),
        deposit_to_withdrawal_minutes=(
            rng.randint(120, 43200) if rng.random() < 0.5 else -1
        ),
        bonus_claims_last_30d=_choice(rng, [0, 1, 2], [75, 20, 5]),
        amount=round(rng.lognormvariate(4.5, 1.0), 2),
        round_amount=rng.random() < 0.15,
    )


def _fraud(rng: random.Random, case_id: str, typology: str) -> Case:
    # Shared fraud-leaning base: attackers favor 4h-8h (iGaming 2025),
    # newer accounts and shared infrastructure more often than legitimate
    # users. Each typology then sharpens its own signal pattern.
    fields = dict(
        case_id=case_id,
        label="fraud",
        typology=typology,
        sector=_choice(rng, SECTORS, [20, 25, 18, 8, 9, 20]),
        region=_choice(rng, REGIONS, [28, 20, 14, 18, 10, 10]),
        journey_stage=_choice(rng, JOURNEY_STAGES, [30, 30, 20, 20]),
        hour_of_day=_choice(rng, range(24), [5, 5, 5, 6, 10, 11, 10, 8, 5, 4, 3, 3,
                                              3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5]),
        account_age_days=rng.randint(0, 90),
        attempts_last_hour=_choice(rng, [1, 2, 3, 5, 8, 12], [30, 25, 20, 13, 8, 4]),
        device_shared_accounts=_choice(rng, [0, 1, 2, 4, 7], [35, 25, 20, 12, 8]),
        ip_shared_accounts=_choice(rng, [0, 1, 2, 4, 8], [35, 25, 20, 12, 8]),
        # National ID dominates forged documents in the 2025-2026 report
        # (72% of forged documents), then passport (13%) and license (10%).
        document_type=_choice(rng, DOCUMENT_TYPES, [65, 15, 12, 8]),
        document_signal=_choice(
            rng, ["none", "inconsistent_fields", "suspected_forgery"], [45, 30, 25]
        ),
        liveness_signal=_choice(
            rng, ["pass", "inconclusive", "suspected_synthetic_media"], [60, 25, 15]
        ),
        device_changed_recently=rng.random() < 0.30,
        password_reset_recently=rng.random() < 0.25,
        small_amount_attempts=_choice(rng, [0, 1, 2], [80, 12, 8]),
        deposit_to_withdrawal_minutes=(
            rng.randint(5, 3000) if rng.random() < 0.6 else -1
        ),
        bonus_claims_last_30d=_choice(rng, [0, 1, 2, 3], [55, 25, 13, 7]),
        amount=round(rng.lognormvariate(4.8, 1.1), 2),
        round_amount=rng.random() < 0.35,
    )

    if typology == "synthetic_identity":
        fields.update(
            journey_stage="onboarding",
            account_age_days=rng.randint(0, 7),
            document_signal=_choice(
                rng, ["inconsistent_fields", "suspected_forgery", "none"], [45, 30, 25]
            ),
            device_shared_accounts=_choice(rng, [1, 2, 4, 7], [30, 35, 22, 13]),
        )
    elif typology == "identity_theft_document_forgery":
        fields.update(
            journey_stage=_choice(rng, ["onboarding", "account_activity"], [75, 25]),
            document_signal=_choice(
                rng, ["suspected_forgery", "inconsistent_fields", "none"], [55, 30, 15]
            ),
            liveness_signal=_choice(
                rng, ["inconclusive", "pass", "suspected_synthetic_media"], [45, 40, 15]
            ),
        )
    elif typology == "account_takeover":
        fields.update(
            journey_stage=_choice(rng, ["account_activity", "withdrawal"], [60, 40]),
            account_age_days=rng.randint(180, 2500),  # victim account is old
            device_changed_recently=rng.random() < 0.85,
            password_reset_recently=rng.random() < 0.75,
            document_signal="none",
            liveness_signal=_choice(rng, ["pass", "inconclusive"], [80, 20]),
            attempts_last_hour=_choice(rng, [2, 3, 5, 8], [30, 35, 25, 10]),
        )
    elif typology == "card_testing":
        fields.update(
            journey_stage=_choice(rng, ["deposit", "account_activity"], [70, 30]),
            small_amount_attempts=rng.randint(4, 40),
            attempts_last_hour=rng.randint(6, 30),
            amount=round(rng.uniform(0.5, 5.0), 2),
            document_signal="none",
            liveness_signal="pass",
        )
    elif typology == "deepfake_liveness":
        fields.update(
            journey_stage="onboarding",
            account_age_days=rng.randint(0, 14),
            liveness_signal=_choice(
                rng, ["suspected_synthetic_media", "inconclusive", "pass"], [60, 30, 10]
            ),
            document_signal=_choice(
                rng, ["none", "inconsistent_fields", "suspected_forgery"], [50, 30, 20]
            ),
        )
    elif typology == "money_mule":
        fields.update(
            journey_stage=_choice(rng, ["deposit", "withdrawal"], [45, 55]),
            account_age_days=rng.randint(0, 60),
            deposit_to_withdrawal_minutes=rng.randint(5, 240),
            amount=round(rng.uniform(500, 20000), 2),
            round_amount=rng.random() < 0.7,
            document_signal="none",
            liveness_signal="pass",
        )
    elif typology == "bonus_abuse_multiaccount":
        fields.update(
            sector=_choice(rng, ["igaming", "video_games", "online_media_dating"],
                           [70, 15, 15]),
            journey_stage=_choice(rng, ["onboarding", "deposit"], [55, 45]),
            account_age_days=rng.randint(0, 21),
            device_shared_accounts=rng.randint(3, 15),
            ip_shared_accounts=rng.randint(3, 20),
            bonus_claims_last_30d=rng.randint(3, 12),
            document_signal=_choice(rng, ["none", "inconsistent_fields"], [70, 30]),
        )
    else:  # pragma: no cover - guarded by generate()
        raise ValueError(f"unknown typology: {typology}")

    return Case(**fields)


def generate(n: int, seed: int = 42, fraud_rate: float = 0.30,
             typologies: list[str] | None = None) -> list[Case]:
    """Generate ``n`` labeled cases, fully determined by ``seed``.

    ``fraud_rate`` is the share of fraud cases (lab oversampling; see the
    module docstring). ``typologies`` optionally restricts which fraud
    typologies appear.
    """
    if n < 0:
        raise ValueError("n must be >= 0")
    if not 0.0 <= fraud_rate <= 1.0:
        raise ValueError("fraud_rate must be between 0 and 1")
    names = list(typologies) if typologies else list(TYPOLOGY_WEIGHTS)
    unknown = [t for t in names if t not in TYPOLOGY_WEIGHTS]
    if unknown:
        raise ValueError(f"unknown typologies: {unknown}")
    weights = [TYPOLOGY_WEIGHTS[t] for t in names]

    rng = random.Random(seed)
    cases = []
    for i in range(n):
        case_id = f"syn-{seed}-{i:06d}"
        if rng.random() < fraud_rate:
            cases.append(_fraud(rng, case_id, _choice(rng, names, weights)))
        else:
            cases.append(_legitimate(rng, case_id))
    return cases


def distribution_summary(cases: list[Case]) -> dict:
    """Counts by label/typology plus basic signal rates, for sanity checks."""
    by_typology: dict[str, int] = {}
    for case in cases:
        by_typology[case.typology] = by_typology.get(case.typology, 0) + 1
    total = len(cases)
    fraud = sum(1 for c in cases if c.label == "fraud")
    night = sum(1 for c in cases if 4 <= c.hour_of_day < 8)
    return {
        "total": total,
        "fraud": fraud,
        "legitimate": total - fraud,
        "fraud_rate": round(fraud / total, 4) if total else 0.0,
        "by_typology": dict(sorted(by_typology.items())),
        "share_04h_08h": round(night / total, 4) if total else 0.0,
    }
