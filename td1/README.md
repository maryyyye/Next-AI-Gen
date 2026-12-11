# TD 1

Les fichiers exécutables du kit officiel restent dans [kit-td1](../kit-td1/); les traces consolidées et la référence restent à la racine du dépôt.

## Données et code

- Traces réelles : [traces-td1.csv](../traces-td1.csv) et les fichiers `state-*.jsonl` / `traces-*.csv` à la racine.
- Références : [reference-td1.csv](../reference-td1.csv), contrôlées par [verify_references.py](../verify_references.py).
- Orchestrateur : [skeleton-multi-llm-en.py](../kit-td1/skeleton-multi-llm-en.py).
- Base locale : [boutique.sqlite](../kit-td1/data/boutique.sqlite).

Pour les exercices et l'environnement du kit, consulter [le README du kit](../kit-td1/README.md). Les évaluations TD2 et les décisions TD3 utilisent ces mêmes traces, sans rejouer d'appels réseau.
