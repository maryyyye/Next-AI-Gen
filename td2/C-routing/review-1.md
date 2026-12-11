# Revue technique 1 — Taux par famille

- Relecteur : GitHub Copilot, vérification technique assistée par IA, 2026-12-11. Ce n'est pas une revue humaine par une autre paire.
- Élément recalculé : `correct / total` par modèle et famille, en retenant la tentative la plus récente par date.
- Preuve : `python3 kit-td1/evaluate-td2.py`; taux et identifiants Cxx dans la sortie et `reports/td2.md`, Étape 3.
- Résultat : GPT-OSS-120B est à 6/6 en F1, 4/4 en F2, 4/4 en F3, et réussit les questions combinées de cet échantillon. Les dénominateurs sont les questions de chaque famille, pas seulement les réponses exécutées.
- Limite notée : certaines familles combinées ne contiennent qu'une ou deux questions; ces taux sont descriptifs de l'échantillon et ne généralisent pas.
- Écart/correction : aucun écart de calcul constaté.
- Validation humaine par la paire : à confirmer.
