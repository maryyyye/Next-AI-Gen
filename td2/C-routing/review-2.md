# Revue technique 2 — Simulateur de routage

- Relecteur : GitHub Copilot, vérification technique assistée par IA, 2026-12-11. Ce n'est pas une revue humaine par une autre paire.
- Élément testé : scénarios `simple`, `complex`, `deferrable`, `urgent`, `budget exhausted`, `high impact` et `unknown capability`.
- Preuve : `python3 kit-td1/atelier-routage.py` depuis la racine; les sept scénarios retournent un résultat structuré.
- Résultat : capacité incluse disponible mène à `run`; une ressource épuisée avec reset avant l'échéance mène à `defer` si la requête peut attendre; urgence, budget nul ou niveau inconnu mènent à `abstain`. Les motifs citent les Cxx associés.
- Limite notée : disponibilités, quotas et scénarios du simulateur sont des hypothèses déterministes, pas des mesures des fournisseurs.
- Écart/correction : aucun écart observé lors de cette exécution.
- Validation humaine par la paire : à confirmer.
