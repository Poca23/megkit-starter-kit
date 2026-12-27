# MEGKit Starter Kit : guide d'utilisation

Ce guide explique comment utiliser les **trois barrières de déploiement** de MEGKit Starter Kit et comment installer ses **thèmes VS Code**. Les barrières bloquent le déploiement si une règle n'est pas respectée, et expliquent comment corriger.

## État actuel

| Élément                                                                           | État                                                                     |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Trois barrières (locale, pre-push, CI)                                            | Disponible                                                               |
| Thèmes MEGKit Dark, Light et Accessible (`megkit-theme/`)                         | Disponible, installation manuelle                                        |
| Commande status (`python3 app/megkit.py status`, depuis la racine du projet)      | Disponible, lecture seule                                                |
| Commandes workspace add et list (`python3 app/megkit.py workspace …`)             | Disponible, registre local                                               |
| Commande workspace remove (`python3 app/megkit.py workspace remove <dossier>`)    | Disponible, dossier conservé                                             |
| Commande workspace open (`python3 app/megkit.py workspace open <dossier>`)        | Disponible, VS Code requis                                               |
| Commandes workspace create, replace et edit (`python3 app/megkit.py workspace …`) | Disponible, confirmation requise                                         |
| Commandes courtes megkit et meg (pipx install --editable .)                       | Disponible depuis le dépôt cloné                                         |
| Terminaux VS Code (megkit terminals generate, depuis la racine du projet)         | Génération locale, confirmation requise                                  |
| Désactivation (`megkit terminals disable`)                                        | Choix interactif, sauvegarde avant suppression/modification              |
| Réglages VS Code MEGKit (`megkit-settings.json`)                                  | Proposition facultative pendant la génération des terminaux              |
| Commande tree (`megkit tree`)                                                     | Disponible, lecture seule                                                |
| Relance des terminaux (`megkit terminals run <nom ou all>`)                       | Disponible, depuis la racine du projet                                   |
| Tout relancer dans VS Code (`Ctrl+Shift+B`, `Cmd+Shift+B` sur macOS)              | Arbre, Infos, Git et Tests ; Shell reste ouvert                          |
| Icônes colorées des terminaux VS Code                                             | Couleurs du thème actif                                                  |
| Terminaux Serveur et Base de données (`megkit terminals generate`)                | Commande configurable, confirmation requise, lancement manuel uniquement |
| Terminal Tests                                                                    | Lance les tests puis `deploy/check.py`                                   |
| Thème (`megkit theme status`)                                                     | Disponible, lecture seule                                                |
| Thème (`megkit theme install`)                                                    | Disponible, avec confirmation et sauvegarde                              |
| Thème (`megkit theme uninstall`)                                                  | Disponible, double confirmation et sauvegarde                            |
| Modules, interface                                                                | Prévu, pas encore livré                                                  |

## Ce que le kit vérifie

| Barrière        | Fichier                    | Quand                         | Effet                   |
| --------------- | -------------------------- | ----------------------------- | ----------------------- |
| 1. Script local | `deploy/check.py`          | À la demande                  | Affiche OK ou ÉCHEC     |
| 2. Hook Git     | `deploy/pre-push`          | À chaque `git push`           | Refuse le push si ÉCHEC |
| 3. CI GitHub    | `.github/workflows/ci.yml` | À chaque push et pull request | Run rouge si ÉCHEC      |

Si vous contournez la barrière 2 (`git push --no-verify`), la barrière 3 bloque quand même.

Le script lance cinq vérifications :

| Vérification              | Règle                                                                                                                                                                             |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `verifier_longueur`       | Aucun fichier ne dépasse la limite de lignes                                                                                                                                      |
| `verifier_syntaxe`        | Python, JSON, XML, TOML ; délimiteurs ; PHP, JS, Shell et Go avec leurs outils ; erreurs courantes HTML, SQL et YAML (voir « Limites ») ; indentation et espaces finaux en Python |
| `verifier_tests_presents` | Chaque fichier de `dossier_features` a son test                                                                                                                                   |
| `verifier_tests`          | La commande de tests réussit                                                                                                                                                      |
| `verifier_empreintes`     | Les fichiers du CORE correspondent à `deploy/empreintes.json` (`config.json` et `ci.yml` exclus)                                                                                  |

Après une modification voulue du CORE, examinez le diff puis lancez `python3 deploy/empreintes.py recalculer`. L'ancien registre est sauvegardé en `.bak`.

**Les fichiers du CORE portent la mention « Cœur MEGKit : ne pas modifier ».**

Chaque contrôle ajoute une ligne (date, projet et résultat) au journal local `~/.megkit/journal.log`.
Pour lire les 20 dernières lignes :

- Linux et macOS : `tail -n 20 ~/.megkit/journal.log`
- Windows (PowerShell) : `Get-Content $HOME\.megkit\journal.log -Tail 20 -Encoding utf8`

## Convention de nommage (obligatoire, fixe)

Pour chaque fichier `<dossier_features>/<dossier>/<fichier>.<ext>`, le test est :

`<dossier_tests>/test_<dossier>_<fichier>.<ext>`

Exemple : `app/features/auth/guard.py` exige `tests/test_auth_guard.py`.

Exceptions : les fichiers `__init__` et `index` n'exigent pas de test.

## Installation dans un projet

**Prérequis** : Python 3.11 ou plus (le script n'a aucune dépendance), Git, un dépôt GitHub.

1. **Copiez** `deploy/` et `.github/workflows/ci.yml` à la racine du projet.
2. **Éditez** `deploy/config.json` : extensions, dossiers, commande de tests (voir tableaux ci-dessous).
3. **Installez le hook** : `sh deploy/install-hook.sh`
4. **Vérifiez** : `python3 deploy/check.py` doit afficher cinq `OK`.
5. **Commitez et poussez** : la CI s'exécute (onglet Actions du dépôt).

Vous pouvez aussi partir du bouton **Use this template** de la page GitHub du dépôt : il crée un nouveau dépôt qui contient déjà ces fichiers. Faites ensuite les étapes 2 à 5.

## Configuration

| Clé                | Rôle                                            |
| ------------------ | ----------------------------------------------- |
| `limite`           | Lignes maximum par fichier                      |
| `extensions`       | Extensions contrôlées                           |
| `sources`          | Dossiers scannés pour la longueur et la syntaxe |
| `dossier_features` | Dossier dont chaque fichier exige un test       |
| `dossier_tests`    | Dossier des tests                               |
| `commande_tests`   | Commande qui lance tous les tests               |

| Langage    | `extensions` | `dossier_features` | `commande_tests`       |
| ---------- | ------------ | ------------------ | ---------------------- |
| Python     | `[".py"]`    | `app/features`     | `python3 tests/run.py` |
| JavaScript | `[".js"]`    | `src/features`     | `npm test`             |
| PHP        | `[".php"]`   | `src/features`     | `vendor/bin/phpunit`   |

La CI fournie installe Python 3.14 (workflow « Barrière 3 - CI »). Pour un projet Node, Java ou Go, ajoutez dans `ci.yml` l'étape d'installation du langage (`actions/setup-node`, etc.) et celle des dépendances (`npm ci`, etc.) **avant** `python3 deploy/check.py`.

## Lire un échec

Chaque message donne le fichier, le pourquoi et la correction.

| Message                                                             | Cause                              | Correction                                               |
| ------------------------------------------------------------------- | ---------------------------------- | -------------------------------------------------------- |
| `… fait N lignes (max 100)`                                         | Fichier trop long                  | Découpez-le                                              |
| `… n'a pas de test`                                                 | Test manquant                      | Créez le fichier indiqué                                 |
| `SyntaxError` ou `IndentationError`, avec fichier, ligne et extrait | Code Python invalide               | Corrigez la syntaxe ou l'indentation à l'endroit indiqué |
| `Délimiteur : « … » mal placé` ou `non fermé`                       | `( ) [ ] { }` déséquilibrés        | Vérifiez la ligne indiquée et celles qui précèdent       |
| `JSONDecodeError`, `ParseError` ou `TOMLDecodeError`                | Fichier JSON, XML ou TOML invalide | Corrigez à l'endroit indiqué                             |
| `Les tests échouent`                                                | Un test échoue                     | Lancez la commande indiquée, corrigez la ligne signalée  |

## Thèmes VS Code

Le dossier `megkit-theme/` contient **MEGKit Dark**, **MEGKit Light**, **MEGKit Accessible Dark** et **MEGKit Accessible Light**, en JSON strict (sans commentaires).

| Fichier                                            | Rôle                                |
| -------------------------------------------------- | ----------------------------------- |
| `megkit-theme/package.json`                        | Déclare les quatre thèmes à VS Code |
| `megkit-theme/themes/megkit-dark.json`             | Thème sombre                        |
| `megkit-theme/themes/megkit-light.json`            | Thème clair                         |
| `megkit-theme/themes/megkit-accessible-dark.json`  | Thème sombre accessible             |
| `megkit-theme/themes/megkit-accessible-light.json` | Thème clair accessible              |

Les thèmes accessibles visent un contraste du texte d'au moins 7:1. Leur rendu selon les différents daltonismes n'a pas encore été testé par des personnes concernées.

**Installation manuelle, dans l'ordre :**

1. Copiez le dossier `megkit-theme/` dans `~/.vscode/extensions/` (Windows : `%USERPROFILE%\.vscode\extensions\`).
2. Rechargez VS Code : `Ctrl+Shift+P`, puis `Developer: Reload Window`.
3. Choisissez le thème : `Ctrl+K Ctrl+T`, puis l'un des quatre thèmes **MEGKit**.

### Mettre à jour le thème installé

Après avoir modifié un thème, depuis la racine du dépôt, recopiez-le (les fichiers installés du même nom sont remplacés).

Linux et macOS :

```sh
cp -r megkit-theme/. ~/.vscode/extensions/megkit-theme/
```

Windows (PowerShell) :

```powershell
Copy-Item -Recurse -Force megkit-theme\* "$env:USERPROFILE\.vscode\extensions\megkit-theme\"
```

Puis rechargez VS Code : `Ctrl+Shift+P`, `Developer: Reload Window`.

Votre `settings.json` personnel n'est pas touché par cette installation. Il reste local et n'est pas versionné.

## Fichiers locaux, non versionnés

| Fichier ou dossier | Pourquoi                                                |
| ------------------ | ------------------------------------------------------- |
| `perso/`           | Notes personnelles (contexte, résumé, feuille de route) |
| `settings.json`    | Réglages personnels de l'éditeur                        |
| .vscode/           | Tâches de terminaux générées localement                 |

Ils sont listés dans `.gitignore`. Ne les ajoutez jamais à un commit.
`terminals.json` reste versionnable et transférable avec le projet.

## Limites

- Le hook n'est pas versionné par Git : relancez `sh deploy/install-hook.sh` après chaque `git clone`.
- Le contrôle de longueur compte des lignes, pas la complexité.
- La convention fixe peut ne pas convenir à un outil de test qui impose ses propres noms (non vérifié pour chaque outil).
- Le thème s'installe à la main pour l'instant. La commande `megkit theme install` est prévue.
- MEGKit détecte une modification, mais ne peut pas empêcher matériellement l'écriture d'un fichier.
- Le contrôle des délimiteurs n'est pas une vérification complète de la syntaxe : de fausses alertes sont possibles (expressions régulières JS, texte JSX avec apostrophes, chaînes PHP sur plusieurs lignes). Ajoutez les extensions voulues dans `extensions`.
- Le kit demande Python 3.11 ou plus (contrôle TOML). Les JSON avec commentaires (`tsconfig.json`, réglages VS Code) sont signalés en erreur s'ils sont contrôlés.
- PHP, JS (`.js`), Shell et Go sont contrôlés avec `php`, `node`, `sh` ou `bash`, et `gofmt`. Si l'outil est absent, un `AVIS` s'affiche et le fichier n'est pas contrôlé par cet outil. Du JSX dans un fichier `.js` est signalé en erreur.
- HTML, SQL et YAML : seules des erreurs courantes sont détectées (balises mal fermées, parenthèses ou guillemets SQL, tabulations d'indentation YAML). De fausses alertes sont possibles.

## Évolutions prévues

1. Modules IA, Thème, Tutorat, Transfert et Interface.
2. Mises à jour sécurisées avec sauvegarde, tests et retour arrière.

Le détail est dans la feuille de route du projet.

## Licence

MIT (voir `LICENSE`).
