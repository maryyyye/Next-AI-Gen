# Revue technique 2 — Diagnostic C11

- Relecteur : GitHub Copilot, vérification technique assistée par IA, 2026-12-11. Ce n'est pas une revue humaine par une autre paire.
- Élément recalculé : référence C11 et écart entre cette référence et la valeur fautive `0`.
- Preuve : `reference-td1.csv`, ligne C11; SQL et résultat client-par-client consignés dans `reports/td2.md`, Étape 2.
- Résultat : la référence est `446690` centimes; les six clients détaillés totalisent `446690`, donc l'écart depuis `0` est exactement `446690` centimes. La trace réelle actuelle contient une seule sortie erronée à `0` (Cohere); GPT-OSS-20B y répond correctement. Le double `0` de GPT-OSS-20B et Cohere est le cas historique fourni, distinct des traces courantes.
- Écart/correction : le rapport distingue explicitement la SQL Cohere archivée de la seconde SQL, qui est une reconstruction et non une citation historique.
- Validation humaine par la paire : à confirmer.
