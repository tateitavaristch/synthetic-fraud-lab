# Synthetic Fraud Lab — laboratório sintético de fraude defensiva

Gerador determinístico de casos sintéticos e rotulados de fraude de
identidade/transacional — legítimo × fraudulento por tipologia — para
treinar equipes e testar regras de detecção **sem nenhum dado real**.
Inclui três cenários defensivos documentados (sinais observáveis e
controles que os barrariam), exportação JSON/CSV e um avaliador simples
que mede o acerto de um conjunto transparente de regras de referência
sobre os casos gerados.

## O contexto: o que os relatórios da Sumsub mostram

A Sumsub verifica identidade para outras empresas: quando um aplicativo
pede foto do documento e selfie para abrir conta, é uma empresa como ela
que confere se o documento é verdadeiro, se o rosto bate e se a pessoa
está viva. Como faz milhões de verificações, ela enxerga como os
fraudadores atacam e publica relatórios anuais com o que viu. A síntese
que motiva este laboratório:

- **A fraude ficou profissional e combinada.** A taxa global de fraude de
  identidade foi de 2,2% das verificações em 2025 (contra 2,6% em 2024 e
  1,1% em 2021); a fraude sofisticada cresceu 180% em um ano e os ataques
  em múltiplas etapas — identidade sintética + deepfake + engenharia
  social + manipulação de dispositivo — subiram de 10% (2024) para 28%
  (2025) de toda a fraude de identidade.
- **Dois lados do ataque.** Na fraude de *primeira parte*, quem se
  verifica é o próprio fraudador: identidade sintética (21%), abuso de
  chargeback (16%), fraude de aplicação (14%), deepfakes (11%) e mulas de
  dinheiro (11%). Na de *terceira parte*, um atacante externo se passa
  por pessoa real ou invade a conta dela: roubo de identidade (28%),
  tomada de conta (19%), teste de cartão (17%), engenharia social (16%) e
  bots (12%).
- **Documento e mídia sintética.** A carteira de identidade responde por
  72% dos documentos forjados (passaporte 13%, carteira de motorista
  10%), e a forja assistida por IA saiu de 0% para 2% dos documentos
  falsos em 2025. No iGaming, 78% dos operadores viram crescer documentos
  falsos gerados por IA, e o Brasil apareceu como ponto quente de
  deepfake (taxa 5x a dos EUA no início de 2025).
- **Horário e etapa importam.** Fraudadores preferem atacar entre 4h e 8h
  da manhã, quando as equipes de compliance estão offline; jogadores
  legítimos se registram por volta das 18h. A etapa mais atacada no
  iGaming é o depósito (41,9% dos operadores), seguida de
  registro/onboarding (23,8%) e saques (22,9%); abuso de bônus é citado
  por 63,8% dos operadores. E 76% das tentativas de fraude acontecem
  *depois* da verificação inicial, durante o uso da conta — verificar na
  entrada não basta.

Fontes (fatos e números citados com atribuição; nenhum texto, gráfico ou
imagem dos relatórios é copiado; os dados são da base de verificações da
própria Sumsub, não estatísticas nacionais nem do mercado inteiro):

- Sumsub, *Identity Fraud Report 2025–2026*:
  https://sumsub.com/fraud-report-2025/ e resumo oficial em
  https://sumsub.com/newsroom/sumsubs-annual-report-fraud-shifts-to-complex-multi-step-schemes-in-2025-agentic-ai-scams-poised-to-surge-in-2026/
- Sumsub, *Identity Fraud Report 2024*:
  https://sumsub.com/fraud-report-2024/
- Sumsub, *State of Identity Verification in the iGaming Industry 2025*:
  https://sumsub.com/igaming-report-2025/

## O problema que o laboratório resolve

Quem constrói ou avalia um detector de fraude precisa de casos rotulados
para medir acerto — mas dado real de fraude é sensível, raro (~2% das
verificações) e não pode circular. Este projeto gera um ambiente de
teste reproduzível: as tipologias e os padrões de sinais acima viram
parâmetros de geração, cada caso nasce com o gabarito (`label` +
`typology`), e qualquer regra pode ser medida contra milhares de casos
em segundos. Serve para treino de equipes, para comparar limiares e para
avaliar os outros projetos defensivos do portfólio.

**Limite duro de desenho:** os cenários são descritos só no nível de
sinais observáveis e controles defensivos. O laboratório não gera
documento falso, identidade sintética utilizável, deepfake, credencial
nem passo a passo de burla de verificação — se um cenário só fizesse
sentido ensinando a atacar, ele não entraria.

## O que tem dentro

- **Gerador determinístico com seed** (`generator.py`): mesma seed, mesmo
  conjunto, byte a byte. Sete tipologias fraudulentas + casos legítimos,
  com padrões de sinais próprios (conta nova e documento inconsistente na
  identidade sintética; conta antiga + troca de dispositivo na tomada de
  conta; rajada de valores mínimos no teste de cartão; depósito-e-saque
  rápido na mula; infraestrutura compartilhada no abuso de bônus...).
- **Três cenários documentados** (`scenarios.py`,
  `docs/cenarios-e-controles.md`): identidade sintética em conta nova;
  tomada de conta com teste de cartão; abuso de bônus multi-conta — cada
  um com sinais, controles e fonte.
- **Exportação/importação JSON e CSV** (`io.py`) e dicionário de dados
  (`docs/dicionario-de-dados.md`).
- **Avaliador com regras de referência transparentes** (`evaluator.py`):
  score 0–100 com motivos nomeados, matriz de confusão, precisão, recall,
  F1, taxa de falso positivo e taxa de sinalização por tipologia.
- **Exemplos versionados** em `examples/` (120 casos em JSON/CSV +
  relatório de avaliação de 20.000 casos) e **30 testes** automatizados
  (`unittest`, só biblioteca padrão — zero dependências).

## Como usar

Requer Python 3.10+. Sem instalar nada, a partir da raiz do repositório:

```bash
# Gerar 5.000 casos rotulados (30% de fraude = sobreamostragem de laboratório)
PYTHONPATH=src python3 -m synthetic_fraud_lab generate --n 5000 --seed 42 --out casos.json
PYTHONPATH=src python3 -m synthetic_fraud_lab generate --n 5000 --seed 42 --format csv --out casos.csv

# Taxa realista (~2,2% das verificações, segundo o relatório 2025-2026)
PYTHONPATH=src python3 -m synthetic_fraud_lab generate --n 50000 --fraud-rate 0.022 --out casos.json

# Medir as regras de referência sobre um arquivo ou sobre casos gerados
PYTHONPATH=src python3 -m synthetic_fraud_lab evaluate --input casos.json
PYTHONPATH=src python3 -m synthetic_fraud_lab evaluate --n 20000 --seed 42 --threshold 50

# Cenários defensivos: listar, detalhar e gerar casos de um cenário
PYTHONPATH=src python3 -m synthetic_fraud_lab scenario --list
PYTHONPATH=src python3 -m synthetic_fraud_lab scenario ato-com-teste-de-cartao --n 1000 --out cenario.json

# Explicar o score caso a caso
PYTHONPATH=src python3 -m synthetic_fraud_lab explain --input casos.json --only-flagged --limit 10

# Testes
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Como biblioteca:

```python
from synthetic_fraud_lab import generate, evaluate, scenario_cases

casos = generate(20000, seed=42, fraud_rate=0.30)
print(evaluate(casos)["precision"], evaluate(casos)["recall"])
```

Numa rodada de exemplo (20.000 casos, seed 42, 30% de fraude, limiar 50 —
relatório completo em `examples/evaluation-report.md`), as regras de
referência atingem precisão ≈ 1,00 e recall ≈ 0,60, com sinalização
quase total em abuso de bônus e teste de cartão e bem menor em tomada de
conta (≈ 0,21): é justamente esse tipo de leitura por tipologia que o
laboratório existe para produzir.

## Glossário

- **Tipologia** — padrão reconhecido de fraude (ex.: teste de cartão).
- **Fraude de primeira parte** — quem se verifica é o próprio fraudador.
- **Fraude de terceira parte** — atacante externo contra pessoa/conta real.
- **Identidade sintética** — identidade montada que não corresponde a uma
  pessoa real única.
- **Tomada de conta (ATO)** — invasão e uso de conta existente de terceiro.
- **Teste de cartão** — validar cartões roubados com valores mínimos.
- **Mula de dinheiro** — conta usada para receber e repassar valores de fraude.
- **Prova de vida (liveness)** — checagem de que há uma pessoa viva diante
  da câmera, não uma foto, vídeo ou mídia sintética.
- **KYC** — *know your customer*: verificação de identidade na abertura.
- **Precisão / recall** — dos casos sinalizados, quantos eram fraude /
  das fraudes, quantas foram sinalizadas.
- **Seed** — número que fixa a geração aleatória e torna o conjunto
  reproduzível.

## Limites honestos

- **Dado sintético não é dado real.** Os padrões de sinais foram
  desenhados a partir das tipologias públicas; distribuições reais têm
  ruído, correlações e comportamentos que este gerador não reproduz.
  Desempenho aqui não prevê desempenho em tráfego real.
- **Circularidade conhecida:** as regras de referência enxergam os mesmos
  sinais que o gerador plantou, por isso a precisão de exemplo é alta
  demais para ser crível fora do laboratório. O valor está em comparar
  regras/limiares entre si e em treinar o raciocínio, não no número
  absoluto.
- **Parâmetros ilustrativos.** Pesos entre tipologias, horários e setores
  são inspirados nas participações públicas dos relatórios, não
  calibrados em nenhuma população. A taxa de fraude padrão (30%) é
  sobreamostragem deliberada para avaliação; a reportada é ~2,2%.
- **Sem promessa de detecção.** Ferramenta educacional e defensiva; uso
  real exigiria validação com dados próprios e revisão humana.
- Nenhum dado pessoal, documento, rosto ou credencial real é usado ou
  gerado. Os números-fonte pertencem à Sumsub e foram obtidos de páginas
  públicas, citados com atribuição e link.

## Licença

MIT — ver `LICENSE`. Autor: Tatei Tavaristch.

---

## English summary

**Synthetic Fraud Lab** is a deterministic generator of labeled synthetic
identity/transaction-fraud cases (legitimate vs. seven fraud typologies)
for training teams and testing detection rules with no real data.
Typologies, signal patterns, attack hours and journey stages follow the
public shares in Sumsub's Identity Fraud Reports 2024 and 2025–2026 and
the iGaming report 2025 (facts cited with attribution and URLs; no report
text copied; figures come from Sumsub's own verification base). It ships
three documented defensive scenarios (synthetic identity on a new
account, account takeover with card testing, multi-account bonus abuse)
described only as observable signals and defensive controls, JSON/CSV
export, a data dictionary, and a transparent reference rule set with an
evaluator reporting precision, recall, F1 and per-typology flag rates.
Python standard library only, seed-reproducible, 30 automated tests.
Honest limits: synthetic performance does not predict real-world
performance, generation parameters are illustrative lab settings (the
default 30% fraud rate deliberately oversamples vs. the reported ~2.2%),
and nothing here produces forged documents, usable synthetic identities,
deepfakes or verification-bypass instructions. MIT license.
