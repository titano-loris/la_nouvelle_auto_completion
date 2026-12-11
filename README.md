# Service d'auto-complétion

Service web qui renvoie les termes d'un dictionnaire commençant par un préfixe donné,
à la manière des suggestions d'un moteur de recherche.


## Démarrage

```bash
git clone https://github.com/titano-loris/la_nouvelle_auto_completion.git
cd la_nouvelle_auto_completion
uv sync
uv run uvicorn app.fast_api:app
```


### Avec Docker

```bash
docker build -t autocomplete .
docker run --rm -p 8000:8000 autocomplete
docker run --rm -p 8000:8000 -e DICTIONNAIRE=starwars_8k_2018.txt autocomplete
```

## Tests et qualité

```bash
uv run pytest -v          # tests unitaires et d'intégration
uv run ruff check .       # analyse du code
uv run ruff format .      # mise en forme
```

La CI GitHub Actions exécute ruff, pytest puis la construction de l'image Docker à chaque push.

## Structure

```
app/
  trie.py       structure de données et normalisation des textes
  dico.py       lecture des dictionnaires EFF
  fast_api.py   API web (FastAPI)
data/           les 5 dictionnaires EFF
tests/          tests du trie, de la lecture des dictionnaires et de l'API
```

## Choix de conception

### Structure de données : un trie

Un trie (arbre de préfixes) range les mots lettre par lettre ; les mots qui commencent
de la même façon partagent le même chemin.

Une recherche se fait en deux temps :
1. descendre le préfixe, lettre par lettre.

2. parcourir les mots situés sous ce nœud, enfants par ordre alphabétique,
   et s'arrêter dès que `limit` mots sont trouvés.

Les résultats sortent ainsi directement dans l'ordre alphabétique, sans tri final,
et seule une petite partie de l'arbre est visitée.



Alternative envisagée : une liste triée avec recherche binaire (`bisect`), en O(log n + k).
Elle est aussi efficace ici ; le trie a été retenu car il exprime naturellement
la recherche par préfixe et se prête aux évolutions (pondération par popularité,
tolérance aux fautes de frappe).

### Casse et Unicode

Les mots sont indexés sous une forme normalisée (Unicode NFC + `casefold()`),
mais renvoyés dans leur orthographe d'origine. Ainsi, « CRYPT » trouve « cryptography »,
et un « é » saisi en un ou deux caractères donne le même résultat.

### Lecture des dictionnaires EFF

Les fichiers fournis n'ont pas tous le même format :
- `eff_large_wordlist.txt` : `11111<tab>abacus`, en UTF-8 ;
- les 4 listes thématiques : un en-tête de plusieurs lignes, puis `1-1-1 aided`
  (trois lancers d'un dé à 20 faces), encodées en **Mac Roman** avec des fins de ligne `\r`.

Le fichier est lu en UTF-8, puis en Mac Roman si ce n'est pas de l'UTF-8 valide.

### Validation des entrées

Les paramètres sont validés par Pydantic (via FastAPI) : `query` de 1 à 100 caractères,
`limit` de 1 à 50. Une entrée invalide renvoie une erreur **422** explicite ;
une entrée inattendue (emoji, caractères spéciaux) renvoie une liste vide, jamais une erreur 500.


## Axes d'amélioration

- **Tests de bout en bout** : interroger l'API servie par le conteneur Docker, avec le vrai dictionnaire.
- **Test de performance automatisé** : suivre le temps de recherche dans la CI (pytest-benchmark).
- **Tests par propriétés** (Hypothesis) : générer des saisies aléatoires pour vérifier qu'aucune ne provoque d'erreur.
- **Couverture de code** : mesurer avec pytest-cov et l'afficher dans la CI.
- **Performance** : précalculer dans chaque nœud les premiers résultats (recherche en O(m)
  au prix de plus de mémoire), ou trier les enfants une fois pour toutes après le chargement.
- **Encodage** : détection automatique (charset-normalizer) pour accepter d'autres fichiers.
- **Plusieurs dictionnaires** : choisir le dictionnaire par requête plutôt qu'au démarrage.


## Extensions d'architecture

**Scénario 1 : on souhaite ajouter un front-end à notre application : quelle techno ? pourquoi ? à quoi faut-il penser ?** Un framework js léger (React) suffit pour un champ de recherche. 
le point a surveiller est d'attendre une courte pause de frappe avant la requete API (debounce).

**Scénario 2 : on souhaite sauvegarder les recherches faites par les utilisateurs pour pouvoir les analyser : quelle techno ? pourquoi ? à quoi faut-il penser ou faire attention ?** 
Enregistrer les recherches, puis les stocker dans une base de donnée adaptée à l'analyse (SQL). il faut faire attention aux données personnelles pour la lois RGPD(anonymisation, durée de conservation).

**Scénario 3 : ton équipe reçoit un ticket d'un bug utilisateur : erreur 500 lorsque l'utilisateur rentre "coucou (sourire)" (l'emoji est important) : que faites-vous ? à quoi cela vous fait penser ?** 
Il faudrait reproduire le bug par un test; analyser la cause (encodage de l'URL, normalisation Unicode, caractère absent de l'index), ensuite corriger pour renvoyer une réponse valide et conserver le test en non-régression.