# TD 2

Cette section organise le travail par paire. Les sources Python restent dans `kit-td1/` afin de conserver les chemins de ressources attendus par le kit officiel.

- [A — Quorum](A-quorum/README.md) : implémentation et essais du vote k-sur-n.
- [B — Consensus](B-consensus/README.md) : comparaison des votes, analyse SQL de C11 et rapport.
- [C — Routage](C-routing/README.md) : politique de routage, ressources TD1 et simulateur.
- Rapport assemblé : [reports/td2.md](../reports/td2.md).

Commandes hors ligne à exécuter depuis la racine du dépôt :

```bash
python3 kit-td1/atelier-vote.py
python3 kit-td1/atelier-vote.py --traces traces-td1.csv --case C02
python3 kit-td1/evaluate-td2.py
python3 kit-td1/atelier-routage.py
```

Les fichiers `review-1.md` et `review-2.md` dans chaque dossier de paire sont des gabarits; ils doivent être remplis par les personnes ayant réellement effectué la revue.
