# MEGKit (My Eco Gate Kits)

> Kit de démarrage modulaire, multi-langage et multi-OS, par Claire Naudin, CND — « Web Is Yours ».

MEGKit pose un cadre de qualité dès le début d'un projet : trois barrières qui bloquent un déploiement non conforme, et chaque échec explique la correction à faire.

**Python 3 seul, bibliothèque standard, aucune dépendance.** Aucun processus permanent.

## État du projet

MEGKit est en construction. Ce dépôt contient aujourd'hui :

- **les trois barrières** (locale, `pre-push`, CI), opérationnelles ;
- **les thèmes MEGKit Dark et MEGKit Light** pour VS Code.

Les commandes `megkit` et `meg`, les modules et l'interface décrits plus bas sont **prévus, pas encore livrés**. Le suivi est dans la feuille de route.

## Principes

| Principe         | Règle                                                                   |
| ---------------- | ----------------------------------------------------------------------- |
| Éco-conception   | Python et bibliothèque standard, peu de code, aucune dépendance inutile |
| Source de vérité | Une seule source par configuration et par palette, rien de dupliqué     |
| Performance      | Aucun processus permanent, aucune réécriture si rien n'a changé         |
| Robustesse       | Aucune écriture silencieuse : confirmation et sauvegarde                |
| Sécurité         | Empreintes d'intégrité et alerte précise sur toute modification externe |
| Transparence     | Fichier, ligne, extrait, action conseillée, et journalisation           |
| Portabilité      | Même code sous Windows, macOS et Linux                                  |

## Utiliser ce dépôt

1. Bouton **Use this template** en haut de la page GitHub.
2. Clonez votre nouveau dépôt, puis :

```bash
sh deploy/install-hook.sh
python3 deploy/check.py
```

3. Éditez `deploy/config.json` pour votre langage.

Guide complet : [docs/megkit-starter-kit.md](docs/megkit-starter-kit.md).

## Les trois barrières

| Barrière    | Où                                                            | Quand                         |
| ----------- | ------------------------------------------------------------- | ----------------------------- |
| 1. Locale   | `python3 deploy/check.py`                                     | À la demande                  |
| 2. Pre-push | `deploy/pre-push`, installé par `deploy/install-hook.sh`      | À chaque `git push`           |
| 3. CI       | `.github/workflows/ci.yml` (« Barrière 3 - CI », Python 3.14) | À chaque push et pull request |

**Contrôles actuels :**

1. longueur des fichiers ;
2. un test par fichier source ;
3. tests verts.

**Évolution prévue :** lint, indentation, syntaxe, limite de lignes et TDD.

## Thèmes VS Code

Le dossier `megkit-theme/` contient **MEGKit Dark** et **MEGKit Light**, au format JSON strict. Palette partagée avec les couleurs d'onglet des terminaux.

**Installation manuelle :**

1. Copiez `megkit-theme/` dans `~/.vscode/extensions/` (Windows : `%USERPROFILE%\.vscode\extensions\`).
2. Rechargez VS Code : `Ctrl+Shift+P`, puis `Developer: Reload Window`.
3. Choisissez le thème : `Ctrl+K Ctrl+T`, puis **MEGKit Dark** ou **MEGKit Light**.

## Structure du dépôt

| Fichier ou dossier                          | Rôle                                    |
| ------------------------------------------- | --------------------------------------- |
| `deploy/check.py`                           | Script des vérifications (barrière 1)   |
| `deploy/config.json`                        | Réglages par projet                     |
| `deploy/pre-push`, `deploy/install-hook.sh` | Hook Git (barrière 2)                   |
| `.github/workflows/ci.yml`                  | CI GitHub (barrière 3)                  |
| `tests/run.py`                              | Lanceur de tests d'exemple, à remplacer |
| `megkit-theme/`                             | Thèmes MEGKit Dark et Light             |
| `docs/megkit-starter-kit.md`                | Guide d'utilisation du template         |
| `LICENSE`                                   | Licence MIT                             |

Les dossiers et fichiers personnels (`perso/`, `settings.json`) sont exclus de Git par `.gitignore`.

## Architecture prévue

### Le cœur (obligatoire, non désactivable)

Qualité, trois barrières, sécurité (empreintes), journal, espaces de travail, mises à jour.

- Chaque fichier du cœur porte la mention « Cœur MEGKit : ne pas modifier » et est en lecture seule.
- Les empreintes sont vérifiées au lancement et à chaque barrière.
- **Limite :** MEGKit détecte et alerte, il ne peut pas empêcher matériellement une écriture sur le disque.

### Modules facultatifs

| Module        | Rôle                                                                |
| ------------- | ------------------------------------------------------------------- |
| **IA**        | Documents de référence pour assistants, sous contrôle d'intégrité   |
| **Terminaux** | Terminaux colorés lancés à l'ouverture du projet dans VS Code       |
| **Thème**     | Installation et choix des thèmes MEGKit                             |
| **Tutorat**   | Guide pas à pas, activé par défaut, skippable et reprenable         |
| **Transfert** | Export et import d'espaces entre machines                           |
| **Interface** | Application de bureau Python, sans navigateur, équivalente à la CLI |

### Commandes prévues

Les commandes sont `megkit` et son alias `meg`.

| Commande                                                                 | Effet                                  |
| ------------------------------------------------------------------------ | -------------------------------------- |
| `megkit install`                                                         | Installation et proposition du tutorat |
| `megkit tutor`                                                           | Tutorat                                |
| `megkit term list`, `add`, `edit`, `remove`, `on`, `off`, `cmd`, `apply` | Gestion des terminaux                  |
| `megkit theme install`, `use`, `off`, `status`, `uninstall`              | Gestion du thème                       |
| `megkit update`, `megkit version`                                        | Mises à jour et version                |
| `megkit workspace add`, `export`, `import`                               | Espaces de travail                     |
| `megkit ui`                                                              | Interface                              |

Distribution envisagée : `pip install megkit` ou `pipx install megkit`.

## Garanties de sécurité

- Aucune écriture silencieuse : aperçu, confirmation et sauvegarde `.bak`.
- Les actions destructrices demandent une **double confirmation** : retaper le nom.
- Mise à jour : cœur obligatoire, modules facultatifs, tests avant application et retour arrière automatique en cas d'échec.
- Votre `settings.json` personnel n'est jamais lu ni modifié. Si MEGKit doit le changer et qu'il contient des commentaires, il s'arrête et indique la ligne à modifier à la main.

## Feuille de route

La feuille de route détaillée est tenue à part. Prochaines étapes :

1. Enregistrer l'état actuel du dépôt.
2. Étendre les barrières (lint, indentation, syntaxe).
3. Créer la commande `megkit` et les modules, dans l'ordre validé.

## Licence

MIT. Voir [LICENSE](LICENSE).
