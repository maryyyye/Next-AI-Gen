# Revue technique 1 — Décisions des quorums

- Relecteur : GitHub Copilot, vérification technique assistée par IA, 2026-12-11. Ce n'est pas une revue humaine par une autre paire.
- Élément vérifié : comparaison des votes 2-sur-3 et 3-sur-5 sur les vingt questions.
- Preuve : `python3 kit-td1/evaluate-td2.py`; tableau et valeurs détaillées dans `reports/td2.md`.
- Résultat : les décisions diffèrent sur C02, C15, C18 et C19. Le 2-sur-3 décide sur 17 questions et s'abstient sur 3; le 3-sur-5 décide également sur 17 et s'abstient sur 3. Toute valeur de référence est évaluée après la décision.
- Écart/correction : aucun écart de recalcul observé sur les sorties. Les traces sont consolidées par `date_utc` maximal, ce qui évite de retenir les échecs d'authentification initiaux de Dots.
- Validation humaine par la paire : à confirmer.
