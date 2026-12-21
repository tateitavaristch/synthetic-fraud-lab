"""Documented defensive scenarios: signals a defender sees, controls that help.

Each scenario describes an attack pattern *only* at the level of observable
signals and defensive controls, following the typologies in Sumsub's public
reports. There is deliberately no description of how to produce a forged
document, a synthetic identity, a deepfake, or any other attack artifact.
"""

from __future__ import annotations

from dataclasses import dataclass

from .generator import Case, generate


@dataclass(frozen=True)
class Scenario:
    slug: str
    title_pt: str
    typologies: tuple[str, ...]
    description_pt: str
    observable_signals_pt: tuple[str, ...]
    defensive_controls_pt: tuple[str, ...]
    source: str


SCENARIOS: dict[str, Scenario] = {
    "identidade-sintetica-conta-nova": Scenario(
        slug="identidade-sintetica-conta-nova",
        title_pt="Identidade sintética em conta nova, de madrugada",
        typologies=("synthetic_identity", "deepfake_liveness"),
        description_pt=(
            "Conta recém-criada tenta verificar identidade fora do horário "
            "comum, com documento apresentando inconsistências, prova de "
            "vida inconclusiva ou sinal de mídia sintética e dispositivo já "
            "visto em outras contas. Combina duas tipologias de primeira "
            "parte que os relatórios mostram crescendo juntas nos ataques "
            "em múltiplas etapas."
        ),
        observable_signals_pt=(
            "conta com poucos dias de vida no onboarding",
            "documento com campos inconsistentes ou suspeita de forja",
            "prova de vida inconclusiva ou sinal de mídia sintética",
            "dispositivo compartilhado com várias outras contas",
            "tentativa entre 4h e 8h",
        ),
        defensive_controls_pt=(
            "revisão humana antes de liberar limites altos em conta nova",
            "verificação reforçada (documento + prova de vida) quando sinais se combinam",
            "limites graduais nos primeiros dias da conta",
            "alerta quando o mesmo dispositivo acumula contas novas",
        ),
        source=(
            "Sumsub Identity Fraud Report 2025-2026 (identidade sintética "
            "21% e deepfakes 11% da fraude de primeira parte; ataques em "
            "múltiplas etapas 10% -> 28%): https://sumsub.com/fraud-report-2025/"
        ),
    ),
    "ato-com-teste-de-cartao": Scenario(
        slug="ato-com-teste-de-cartao",
        title_pt="Tomada de conta seguida de teste de cartão",
        typologies=("account_takeover", "card_testing"),
        description_pt=(
            "Conta antiga muda de dispositivo, redefine a senha e, em "
            "seguida, dispara muitas tentativas de valor muito pequeno — "
            "padrão clássico de quem valida cartões roubados dentro de "
            "uma conta tomada. Duas tipologias de terceira parte dos "
            "relatórios aparecendo na mesma sessão."
        ),
        observable_signals_pt=(
            "conta antiga com troca recente de dispositivo",
            "redefinição de senha recente",
            "rajada de tentativas de valor mínimo em pouco tempo",
            "atividade fora do horário habitual da conta",
        ),
        defensive_controls_pt=(
            "autenticação reforçada após troca de dispositivo ou senha",
            "limite de velocidade para tentativas de valor mínimo",
            "congelar saques por janela curta após redefinição de senha",
            "avisar o titular por canal já conhecido sobre a troca de dispositivo",
        ),
        source=(
            "Sumsub Identity Fraud Report 2025-2026 (tomada de conta 19% e "
            "teste de cartão 17% da fraude de terceira parte): "
            "https://sumsub.com/fraud-report-2025/"
        ),
    ),
    "abuso-de-bonus-multi-conta": Scenario(
        slug="abuso-de-bonus-multi-conta",
        title_pt="Abuso de bônus com múltiplas contas",
        typologies=("bonus_abuse_multiaccount",),
        description_pt=(
            "Várias contas novas, vindas do mesmo dispositivo e do mesmo "
            "IP, reivindicam bônus em sequência num setor de apostas/"
            "jogos. O relatório de iGaming aponta abuso de bônus entre as "
            "ameaças mais citadas pelos operadores e o depósito como a "
            "etapa mais atacada."
        ),
        observable_signals_pt=(
            "muitas contas novas no mesmo dispositivo/IP",
            "reivindicações de bônus repetidas em 30 dias",
            "contas com poucos dias de vida concentradas no onboarding/depósito",
        ),
        defensive_controls_pt=(
            "regra de uma conta por pessoa/dispositivo para bônus",
            "verificação de identidade antes do primeiro saque de bônus",
            "fila de revisão para clusters de contas novas compartilhando infraestrutura",
        ),
        source=(
            "Sumsub State of Identity Verification in the iGaming Industry "
            "2025 (abuso de bônus citado por 63,8% dos operadores; depósito "
            "é a etapa mais atacada, 41,9%): https://sumsub.com/igaming-report-2025/"
        ),
    ),
}


def scenario_cases(slug: str, n: int = 200, seed: int = 7,
                   fraud_rate: float = 0.5) -> list[Case]:
    """Labeled cases for one scenario (its typologies vs. legitimate)."""
    if slug not in SCENARIOS:
        raise ValueError(f"unknown scenario: {slug} (have: {sorted(SCENARIOS)})")
    scenario = SCENARIOS[slug]
    return generate(n, seed=seed, fraud_rate=fraud_rate,
                    typologies=list(scenario.typologies))
