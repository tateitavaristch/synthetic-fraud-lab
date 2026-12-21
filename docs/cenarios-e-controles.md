# Cenários defensivos e controles

Três cenários documentados, descritos apenas no nível de **sinais
observáveis** e **controles defensivos** — o que uma equipe de prevenção
vê e o que ela pode fazer. Não há nenhuma descrição de como produzir
documento forjado, identidade sintética, deepfake ou qualquer artefato de
ataque. Os mesmos cenários estão no código (`scenarios.py`) e na CLI:

```bash
PYTHONPATH=src python3 -m synthetic_fraud_lab scenario --list
PYTHONPATH=src python3 -m synthetic_fraud_lab scenario ato-com-teste-de-cartao --n 1000
```

## 1. Identidade sintética em conta nova, de madrugada

Conta recém-criada tenta verificar identidade fora do horário comum, com
documento apresentando inconsistências, prova de vida inconclusiva ou
sinal de mídia sintética e dispositivo já visto em outras contas. Combina
duas tipologias de primeira parte que os relatórios mostram crescendo
juntas nos ataques em múltiplas etapas.

- **Sinais:** conta com poucos dias no onboarding; documento inconsistente
  ou com suspeita de forja; prova de vida inconclusiva ou com sinal de
  mídia sintética; dispositivo compartilhado com várias contas; tentativa
  entre 4h e 8h.
- **Controles:** revisão humana antes de limites altos em conta nova;
  verificação reforçada quando sinais se combinam; limites graduais nos
  primeiros dias; alerta para dispositivo acumulando contas novas.
- **Fonte:** Sumsub Identity Fraud Report 2025–2026 — identidade sintética
  21% e deepfakes 11% da fraude de primeira parte; ataques em múltiplas
  etapas de 10% (2024) para 28% (2025).
  https://sumsub.com/fraud-report-2025/

## 2. Tomada de conta seguida de teste de cartão

Conta antiga muda de dispositivo, redefine a senha e dispara muitas
tentativas de valor muito pequeno — padrão de quem valida cartões
roubados dentro de uma conta tomada. Duas tipologias de terceira parte na
mesma sessão.

- **Sinais:** conta antiga com troca recente de dispositivo; redefinição
  de senha recente; rajada de tentativas de valor mínimo; atividade fora
  do horário habitual.
- **Controles:** autenticação reforçada após troca de dispositivo/senha;
  limite de velocidade para valores mínimos; congelar saques por janela
  curta após redefinição de senha; avisar o titular por canal conhecido.
- **Fonte:** Sumsub Identity Fraud Report 2025–2026 — tomada de conta 19%
  e teste de cartão 17% da fraude de terceira parte.
  https://sumsub.com/fraud-report-2025/

## 3. Abuso de bônus com múltiplas contas

Várias contas novas, do mesmo dispositivo e IP, reivindicam bônus em
sequência num setor de apostas/jogos.

- **Sinais:** muitas contas novas no mesmo dispositivo/IP; bônus repetidos
  em 30 dias; contas novas concentradas em onboarding/depósito.
- **Controles:** uma conta por pessoa/dispositivo para bônus; verificação
  de identidade antes do primeiro saque de bônus; fila de revisão para
  clusters de contas novas compartilhando infraestrutura.
- **Fonte:** Sumsub, State of Identity Verification in the iGaming
  Industry 2025 — abuso de bônus citado por 63,8% dos operadores; depósito
  é a etapa mais atacada (41,9%).
  https://sumsub.com/igaming-report-2025/
