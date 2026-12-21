# Dicionário de dados

Cada caso é um evento sintético de verificação/transação com rótulo
conhecido. Nenhum campo contém dado pessoal real: não há nome, documento,
conta, IP ou dispositivo de verdade — só sinais agregados inventados pelo
gerador.

| Campo | Tipo | Significado |
|---|---|---|
| `case_id` | texto | Identificador sintético (`syn-<seed>-<índice>`). |
| `label` | texto | `legitimate` ou `fraud` — o gabarito do caso. |
| `typology` | texto | `legitimate` ou uma das 7 tipologias (abaixo). |
| `sector` | texto | Setor do evento (mídia online/dating, serviços financeiros, cripto, serviços profissionais, videogames, iGaming). |
| `region` | texto | Região agregada (América Latina, Europa, América do Norte, APAC, Oriente Médio, África). |
| `journey_stage` | texto | Etapa da jornada: `onboarding`, `deposit`, `withdrawal`, `account_activity`. |
| `hour_of_day` | inteiro 0–23 | Hora local do evento. Fraudadores tendem a 4h–8h nos relatórios. |
| `account_age_days` | inteiro | Idade da conta em dias. |
| `attempts_last_hour` | inteiro | Tentativas da conta na última hora (velocidade). |
| `device_shared_accounts` | inteiro | Outras contas já vistas no mesmo dispositivo. |
| `ip_shared_accounts` | inteiro | Outras contas já vistas do mesmo IP. |
| `document_type` | texto | `national_id`, `passport`, `drivers_license` ou `none_document_free`. |
| `document_signal` | texto | `none`, `inconsistent_fields` ou `suspected_forgery` — resultado de uma checagem documental, não o documento. |
| `liveness_signal` | texto | `pass`, `inconclusive` ou `suspected_synthetic_media` — resultado de uma prova de vida, não a mídia. |
| `device_changed_recently` | booleano | Troca recente de dispositivo. |
| `password_reset_recently` | booleano | Redefinição de senha recente. |
| `small_amount_attempts` | inteiro | Tentativas de valor mínimo recentes (sinal de teste de cartão). |
| `deposit_to_withdrawal_minutes` | inteiro | Minutos entre depósito e saque; `-1` quando não se aplica. |
| `bonus_claims_last_30d` | inteiro | Bônus reivindicados nos últimos 30 dias. |
| `amount` | número | Valor sintético em unidades monetárias genéricas. |
| `round_amount` | booleano | Valor redondo (sinal fraco usado em monitoramento). |

## Tipologias

Fraude de **primeira parte** (quem se verifica é o fraudador):

- `synthetic_identity` — identidade sintética em conta nova.
- `deepfake_liveness` — mídia sintética na prova de vida.
- `money_mule` — conta usada para movimentar e sacar rápido.
- `bonus_abuse_multiaccount` — múltiplas contas para abusar de bônus.

Fraude de **terceira parte** (atacante externo contra pessoa/conta real):

- `identity_theft_document_forgery` — roubo de identidade com documento forjado.
- `account_takeover` — tomada de conta existente.
- `card_testing` — teste de cartões com valores mínimos.

Os pesos relativos entre tipologias e os padrões de sinais são parâmetros
de laboratório inspirados nas participações públicas dos relatórios da
Sumsub (ver README), não estimativas calibradas de nenhuma população real.
