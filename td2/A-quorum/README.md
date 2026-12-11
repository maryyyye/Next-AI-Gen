# Paire A — Quorum

## Sources

- Vote : [Orchestrateur.vote_k_sur_n](../../kit-td1/skeleton-multi-llm-en.py).
- Banc de tests : [atelier-vote.py](../../kit-td1/atelier-vote.py).

## Vérification

Depuis la racine du dépôt :

```bash
python3 kit-td1/atelier-vote.py
python3 kit-td1/atelier-vote.py --traces traces-td1.csv --case C02
```

Le vote exclut du décompte les propositions non exécutées sans les retirer de `n`, refuse les modèles dupliqués et s'abstient sans majorité. La référence est consultée seulement après la décision.

## Revues

- [Revue 1](review-1.md)
- [Revue 2](review-2.md)
