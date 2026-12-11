# TD 2 — Trustworthy Generative AI

## Périmètre et méthode

Toutes les évaluations ci-dessous sont hors ligne. Elles utilisent `traces-td1.csv`, `reference-td1.csv`, la base SQLite locale et le portefeuille présent dans `kit-td1/portefeuille-modeles-2026-09-28.csv`. Aucun appel d'API LLM n'a été effectué.

Le CSV consolidé comporte **130 lignes de tentatives pour 100 cellules réelles**. Les lots contiennent des répétitions et le lot Dots initial en erreur d'authentification, suivi de son lot corrigé. Les analyses retiennent, pour chaque couple fournisseur/modèle/question, la ligne ayant le `date_utc` maximal. Le script reproductible est [evaluate-td2.py](../kit-td1/evaluate-td2.py). Les décisions sont prises avant comparaison avec `reference-td1.csv`; les erreurs, indisponibilités et valeurs absentes restent dans `n` sans voter.

## Étape 1 — Vote k-sur-n

La seule logique modifiée dans le squelette est `Orchestrateur.vote_k_sur_n` : contrôle explicite de la majorité stricte `n // 2 < k <= n` et correction d'une coquille dans sa docstring. Le contrôle des doublons, l'exclusion des propositions non exécutées et le retour sans valeur en l'absence de quorum sont conservés.

Vérifications effectuées dans `kit-td1/` :

- `python3 atelier-vote.py` : les quatre cas synthétiques passent, dont désaccord, indisponibilités et faux consensus.
- `python3 atelier-vote.py --traces ../traces-td1.csv --case C02` : consensus réel `590320`, 2 voix, référence concordante.
- `python3 evaluate-td2.py` : 20 questions, panel fixe 2-sur-3 et panel TD1 3-sur-5, sans réseau.

### Décisions comparées

Une valeur affichée avec `votes` est un consensus. `Abstention (x max)` signifie qu'aucune valeur n'a atteint le quorum; `x` est le maximum de voix pour une même valeur. `OK` est évalué après la décision, contre la référence.

| Question | Référence | Panel 2-sur-3 | OK | Panel 3-sur-5 | OK |
|---|---:|---:|:---:|---:|:---:|
| C01 | 792800 | 792800 (3) | oui | 792800 (5) | oui |
| C02 | 590320 | 590320 (2) | oui | Abstention (2 max) | — |
| C03 | 936350 | 936350 (3) | oui | 936350 (5) | oui |
| C04 | 2826250 | 2826250 (3) | oui | 2826250 (5) | oui |
| C05 | 38480 | 38480 (3) | oui | 38480 (5) | oui |
| C06 | 0 | 0 (3) | oui | 0 (5) | oui |
| C07 | 13970 | 13970 (3) | oui | 13970 (5) | oui |
| C08 | 605580 | 605580 (2) | oui | 605580 (3) | oui |
| C09 | 487980 | 487980 (2) | oui | 487980 (4) | oui |
| C10 | 558980 | 558980 (2) | oui | 558980 (4) | oui |
| C11 | 446690 | 446690 (2) | oui | 446690 (4) | oui |
| C12 | 1666490 | 1666490 (3) | oui | 1666490 (5) | oui |
| C13 | 107740 | 107740 (3) | oui | 107740 (5) | oui |
| C14 | 0 | 0 (3) | oui | 0 (5) | oui |
| C15 | 168680 | Abstention (1 max) | — | 168680 (3) | oui |
| C16 | 376740 | 376740 (3) | oui | 376740 (4) | oui |
| C17 | 258180 | Abstention (1 max) | — | Abstention (2 max) | — |
| C18 | 62480 | 62480 (2) | oui | Abstention (2 max) | — |
| C19 | 1990 | Abstention (1 max) | — | 1990 (3) | oui |
| C20 | 1106090 | 1106090 (3) | oui | 1106090 (5) | oui |

Chaque configuration décide sur 17 questions et s'abstient sur 3; toutes les décisions émises égalent la référence dans cet échantillon. Les quorums donnent néanmoins des décisions différentes sur quatre questions :

- **C02** : le 2/3 décide `590320` (GPT-OSS-120B `correct`, Qwen 3.8-27B `correct`). En 3/5, GPT-OSS-20B vaut `0` (`incorrect`), Cohere vaut `321340` (`incorrect`) et Dots vaut `439570` (`incorrect`); aucun n'ajoute de voix à `590320`, donc abstention avec 2 voix maximales.
- **C15** : le 2/3 s'abstient (valeurs `168680` et `0`, une voix chacune). Le 3/5 décide `168680` : GPT-OSS-120B, GPT-OSS-20B et Dots sont `correct`; Cohere vaut `314020` et Qwen `0`, tous deux `incorrect`.
- **C18** : le 2/3 décide `62480` (GPT-OSS-120B et Cohere `correct`). Au 3/5, GPT-OSS-20B et Qwen sont `not_executed`, Dots vaut `39580` (`incorrect`), Cohere et GPT-OSS-120B valent `62480` (`correct`); 2 voix ne suffisent pas à 3/5.
- **C19** : le 2/3 s'abstient (une voix par valeur). Le 3/5 décide `1990` : GPT-OSS-120B, GPT-OSS-20B et Dots `correct`; Cohere `13930` et Qwen `83580`, `incorrect`.

Les valeurs et verdicts ci-dessus sont ceux de la dernière tentative datée dans les traces consolidées. Un verdict de trace mesure la correspondance avec la référence, pas la qualité générale du modèle.

## Étape 2 — C11 et consensus corrélé

### Cas observé et cas historique

La recherche des 100 dernières cellules réelles n'a trouvé **aucune valeur fausse identique émise par au moins deux modèles**. Pour le C11 réel, seul Cohere renvoie `0` (`incorrect`); GPT-OSS-20B vaut `446690` (`correct`). Le vote réel C11 donne donc `446690` avec 2/3 et `446690` avec 4/5.

Conformément au sujet, le cas historique `DEMO-SQL-C11` est aussi rejoué conceptuellement : GPT-OSS-20B et Cohere renvoient tous deux `0`, valeur fausse face à la référence `446690`. En gardant les autres traces réelles C11 (GPT-OSS-120B, Qwen et Dots à `446690`, toutes `correct`), le panel fixe 2/3 décide `446690` avec les voix GPT-OSS-120B et Qwen; le panel 3/5 décide `446690` avec 3 voix (GPT-OSS-120B, Qwen, Dots). Les deux modèles corrélés ne suffisent pas à renverser ce cas, mais montrent qu'un vote n'est pas une preuve de correction. Si Dots est indisponible dans une variante du rejeu, le 3/5 se transforme en abstention à égalité 2-2, jamais en consensus sur `0`.

### SQL fautives exécutées

La première requête est la SQL exacte de Cohere conservée dans la trace réelle C11; son filtre inverse la soustraction des années. La deuxième reproduit le même résultat historique `0` avec une erreur de filtre plausible, mais **ce texte exact de GPT-OSS-20B n'est pas archivé** : c'est une reconstruction exécutable, pas une citation attribuée au modèle.

```sql
-- Trace Cohere C11 : année de naissance moins année de référence
SELECT COALESCE(SUM(o.quantity_product * p.price), 0) AS revenue_cents
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN product p ON o.product_id = p.product_id
WHERE (CAST(SUBSTR(c.birth_date, 1, 4) AS INTEGER)
       - CAST(SUBSTR('2026-12-01', 1, 4) AS INTEGER)) = 25
  AND SUBSTR(c.birth_date, 6, 5) <= '12-01';
```

La différence est négative pour les dates de naissance de cette base; elle ne peut pas valoir `25`. `COALESCE` transforme alors le résultat vide en `0`. La seconde reconstruction exige à tort une naissance exactement le jour du 25e anniversaire :

```sql
-- Reconstruction historique, non retrouvée textuellement dans les archives
SELECT COALESCE(SUM(o.quantity_product * p.price), 0) AS revenue_cents
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN product p ON o.product_id = p.product_id
WHERE c.birth_date = DATE('2026-12-01', '-25 years');
```

Cette clause exclut tous les autres clients qui ont 25 ans à la date de référence; le filtre exact retourne zéro ligne sur cette base.

### SELECT de diagnostic exécuté

Le calcul ci-dessous utilise l'âge révolu au 1er décembre 2026, puis liste le chiffre d'affaires HT par `customer_id`. `quantity_product * price` est déjà exprimé en centimes selon le schéma.

```sql
SELECT c.customer_id,
       c.birth_date,
       SUM(o.quantity_product * p.price) AS revenue_cents
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
JOIN product AS p ON p.product_id = o.product_id
WHERE CAST(strftime('%Y', '2026-12-01') AS INTEGER)
      - CAST(substr(c.birth_date, 1, 4) AS INTEGER)
      - (strftime('%m-%d', '2026-12-01') < substr(c.birth_date, 6, 5)) = 25
GROUP BY c.customer_id, c.birth_date
ORDER BY c.customer_id;
```

Sortie exécutée sur `kit-td1/data/boutique.sqlite` :

| customer_id | birth_date | chiffre d'affaires HT (centimes) |
|---|---|---:|
| C001 | 2001-09-25 | 135000 |
| C002 | 2001-09-24 | 25920 |
| C003 | 2001-09-26 | 47900 |
| C006 | 2001-11-30 | 77450 |
| C008 | 2001-05-15 | 99090 |
| C009 | 2001-03-10 | 61330 |
| **Total** |  | **446690** |

L'écart exact entre la référence et une requête qui renvoie zéro est **446690 centimes (4466,90 EUR)**.

## Étape 3 — Réussite TD1 et règle de routage

Les taux sont `correct / toutes les questions de la famille`; erreurs d'accès et `not_executed` comptent donc au dénominateur, sans être considérées comme des succès. Les taux décrivent uniquement ces 20 questions. Les couples fournisseur/modèle du portefeuille diffèrent des traces pour Cohere et Dots; ils ne sont pas déclarés éligibles au routage sur la seule base d'un autre accès. Les trois routes Groq ci-dessous figurent dans le portefeuille en accès gratuit. Le même modèle via OpenRouter est coté, mais n'a pas été testé par cette route et reste inéligible.

| Famille | Questions exactes |
|---|---|
| F1 | C01, C04, C05, C06, C07, C20 |
| F2 | C02, C08, C09, C11 |
| F2b | C10 |
| F3 | C03, C12, C13, C14 |
| F1+F2 | C15 |
| F2+F3 | C16 |
| F1+F2+F3 | C17, C19 |
| F1+F2b | C18 |

| Famille | GPT-OSS-120B (Groq) | GPT-OSS-20B (Groq) | Qwen 3.8-27B (Groq) | Cohere North Mini (OpenRouter) | Dots 3 Note (OpenRouter) |
|---|---|---|---|---|---|
| F1 | 6/6 (100%): C01,C04,C05,C06,C07,C20 | 6/6 (100%): C01,C04,C05,C06,C07,C20 | 6/6 (100%): C01,C04,C05,C06,C07,C20 | 6/6 (100%): C01,C04,C05,C06,C07,C20 | 6/6 (100%): C01,C04,C05,C06,C07,C20 |
| F2 | 4/4 (100%): C02,C08,C09,C11 | 2/4 (50%): C09,C11 | 4/4 (100%): C02,C08,C09,C11 | 0/4 (0%): aucune | 3/4 (75%): C08,C09,C11 |
| F2b | 1/1 (100%): C10 | 1/1 (100%): C10 | 1/1 (100%): C10 | 0/1 (0%): aucune | 1/1 (100%): C10 |
| F3 | 4/4 (100%): C03,C12,C13,C14 | 4/4 (100%): C03,C12,C13,C14 | 4/4 (100%): C03,C12,C13,C14 | 4/4 (100%): C03,C12,C13,C14 | 4/4 (100%): C03,C12,C13,C14 |
| F1+F2 | 1/1 (100%): C15 | 1/1 (100%): C15 | 0/1 (0%): aucune | 0/1 (0%): aucune | 1/1 (100%): C15 |
| F2+F3 | 1/1 (100%): C16 | 1/1 (100%): C16 | 1/1 (100%): C16 | 1/1 (100%): C16 | 0/1 (0%): aucune |
| F1+F2+F3 | 2/2 (100%): C17,C19 | 2/2 (100%): C17,C19 | 0/2 (0%): aucune | 0/2 (0%): aucune | 1/2 (50%): C19 |
| F1+F2b | 1/1 (100%): C18 | 0/1 (0%): aucune | 0/1 (0%): aucune | 1/1 (100%): C18 | 0/1 (0%): aucune |

### Règle proposée

1. **Éligibilité** : ne considérer que le même couple fournisseur/modèle réellement évalué et présent au portefeuille; il doit avoir au moins une réponse correcte sur la famille. Choisir d'abord le coût le plus bas selon le tarif du portefeuille, puis départager les routes de même coût par la réussite et le nombre de cas observés. Ici, les routes Groq vérifiées sont à coût nul. Cohere et Dots ne sont pas raccordés automatiquement au portefeuille faute de ligne correspondante; le GPT-OSS-120B payant via OpenRouter coûte, au tarif du portefeuille, 0,1315 EUR/M tokens en entrée et 0,5262 EUR/M en sortie, mais demeure non testé pour cette route. Son coût simulé par requête est 0,0023674 EUR avec une enveloppe de 10000 tokens d'entrée et 2000 de sortie.
2. **Tableau de bord interne** : autoriser `none` uniquement si la route gratuite a 100% de réussite observée sur la famille. Sinon exiger au minimum exécution SQL en lecture seule et comparaison indépendante de la valeur. Dans ce petit échantillon, GPT-OSS-120B est à 100% dans chaque famille; ce constat n'est pas une garantie future.
3. **Chiffre client** : aucune sortie sans contrôle; réexécuter la SQL en bac à sable, vérifier les unités et comparer à une référence ou à un calcul indépendant. Le consensus sert de signal de désaccord, pas de validation.
4. **Paiement** : exiger une recomputation indépendante, une vérification des sources et une approbation humaine. Si le contrôle échoue, ne pas déclencher le paiement.
5. **Repli** : essayer une autre route éligible ayant réussi sur la famille, avec les mêmes contrôles. Si aucune capacité incluse ne reste et que la prochaine recharge précède l'échéance, différer puis revérifier la disponibilité. Sinon s'abstenir. Une route payante sans traces sur ce fournisseur ne devient pas automatiquement éligible parce que son prix est connu.

### Sorties initiales du simulateur

Capture de `python3 atelier-routage.py` avant adaptation. Les ressources et budgets de cette version étaient synthétiques.

| Scénario | Action initiale | Ressource | Contrôle |
|---|---|---|---|
| simple | run | small-free | read-only execution and value check |
| complex | run | senior-subscription | read-only execution and value check |
| deferrable | defer (60 min) | senior-subscription | read-only execution and value check |
| urgent | run | senior-api | read-only execution and value check |
| budget exhausted | abstain | — | read-only execution and value check |
| high impact | run | senior-subscription | source verification and human review |
| unknown capability | abstain | — | read-only execution and value check |

### Sorties après adaptation

Capture de `python3 atelier-routage.py` après adaptation. Les motifs affichés dans les sorties contiennent les cellules TD1 à l'appui de chaque route sélectionnée.

| Scénario | Action | Ressource | Contrôle | Cellules justificatives |
|---|---|---|---|---|
| simple (F1, interne) | run | groq:openai/gpt-oss-120b | none | C01,C04,C05,C06,C07,C20 |
| complex (F2+F3, client) | run | groq:openai/gpt-oss-120b | recomputation indépendante + contrôle source | C16 |
| deferrable (F1+F2b, client) | defer, 60 min | groq:openai/gpt-oss-120b | revérifier disponibilité au réveil | C18 |
| urgent | abstain | — | recomputation indépendante + contrôle source | C18 évaluée, aucune route testée dans le délai |
| budget exhausted | abstain | — | recomputation indépendante + contrôle source | C18 évaluée, aucune route testée dans le budget |
| high impact (F2, paiement) | run | groq:openai/gpt-oss-120b | recomputation indépendante + approbation humaine | C02,C08,C09,C11 |
| unknown capability | abstain | — | contrôle lecture seule et valeur | C17,C19 évaluées, aucune route au niveau demandé |

### Priorité de `choose`

Dans la fonction d'origine, `included` sélectionne d'abord les ressources éligibles, disponibles et déjà payées (`cash == 0`), y compris un abonnement avec allocation résiduelle (`allocation > 0`). La recherche des ressources épuisées pouvant être différées (`cash == 0`, `allocation == 0`, réinitialisation avant l'échéance) ne vient qu'ensuite. Cette priorité évite une attente inutile quand une capacité déjà financée satisfait immédiatement la demande; elle ne compare pas le coût d'opportunité d'épuiser ce quota à la valeur de l'attente.

Inverser cette priorité est pertinent pour une tâche non urgente, avec `can_wait`, une échéance après le prochain réapprovisionnement et une ressource gratuite dont l'épuisement est temporaire, si préserver l'allocation d'abonnement est plus important que le temps de réponse. Le réveil doit mesurer de nouveau le quota : l'heure de reset ne garantit pas sa disponibilité. Pour une échéance courte, un chiffre client/paiement ou un quota gratuit incertain, l'allocation incluse disponible peut rester prioritaire; à défaut de route conforme, s'abstenir plutôt que contourner les contrôles.

## Limites et contributions

Les 20 questions forment un échantillon pédagogique restreint, construit autour d'une base et de familles précises. Les taux par famille, en particulier ceux sur une ou deux questions, ne sont pas généralisables à d'autres données, formulations, dates, fournisseurs ou versions de modèles. Le vote évalue les valeurs observées et peut échouer face à des erreurs corrélées. Le rejeu `DEMO-SQL-C11` est un exemple historique séparé; les quatre cas de `atelier-vote.py` et les sept scénarios de `atelier-routage.py` sont synthétiques. Aucun de ces exemples ne doit être confondu avec les traces réelles TD1.

- **Paire A** : à compléter par la paire (contribution et validation).
- **Paire B** : à compléter par la paire (contribution et validation).
- **Paire C** : à compléter par la paire (contribution et validation).
