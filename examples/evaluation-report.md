# Relatório de avaliação de exemplo (dados sintéticos)

Gerado por `examples/generate_examples.py` com seed 42: 20.000 casos
sintéticos, 30% de fraude (sobreamostragem de laboratório — a taxa
real reportada é de ~2,2% das verificações). Mede as regras de
referência transparentes de `evaluator.py`. Desempenho em dado
sintético não prevê desempenho em tráfego real.

## Distribuição do conjunto

```json
{
  "total": 20000,
  "fraud": 6003,
  "legitimate": 13997,
  "fraud_rate": 0.3001,
  "by_typology": {
    "account_takeover": 1105,
    "bonus_abuse_multiaccount": 577,
    "card_testing": 784,
    "deepfake_liveness": 570,
    "identity_theft_document_forgery": 1127,
    "legitimate": 13997,
    "money_mule": 608,
    "synthetic_identity": 1232
  },
  "share_04h_08h": 0.1686
}
```

## Métricas das regras de referência (limiar 50)

```json
{
  "threshold": 50,
  "total": 20000,
  "confusion": {
    "tp": 3603,
    "fp": 1,
    "tn": 13996,
    "fn": 2400
  },
  "precision": 0.9997,
  "recall": 0.6002,
  "f1": 0.7501,
  "accuracy": 0.88,
  "false_positive_rate": 0.0001,
  "per_typology_flag_rate": {
    "account_takeover": {
      "total": 1105,
      "flagged": 234,
      "rate": 0.2118
    },
    "bonus_abuse_multiaccount": {
      "total": 577,
      "flagged": 577,
      "rate": 1.0
    },
    "card_testing": {
      "total": 784,
      "flagged": 758,
      "rate": 0.9668
    },
    "deepfake_liveness": {
      "total": 570,
      "flagged": 381,
      "rate": 0.6684
    },
    "identity_theft_document_forgery": {
      "total": 1127,
      "flagged": 723,
      "rate": 0.6415
    },
    "legitimate": {
      "total": 13997,
      "flagged": 1,
      "rate": 0.0001
    },
    "money_mule": {
      "total": 608,
      "flagged": 179,
      "rate": 0.2944
    },
    "synthetic_identity": {
      "total": 1232,
      "flagged": 751,
      "rate": 0.6096
    }
  }
}
```
