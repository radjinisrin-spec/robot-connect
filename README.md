# robot-connect

Un skill Claude Code qui vous guide **pas à pas** pour connecter Claude Code à **Autodesk Robot Structural Analysis Professional**, même si vous n'y connaissez rien. Une fois la connexion faite, vous pouvez interroger votre modèle ouvert : « liste les sections utilisées », « donne-moi les réactions d'appui maximales », « quelle est la flèche maximale des poutres ? »… Si vous l'autorisez, Claude peut aussi modifier le modèle : créer des nœuds, des barres, des charges ou des combinaisons.

Il s'appuie sur le serveur MCP gratuit et open source **robot-structural-mcp** : [brdz4/robot-mcp](https://github.com/brdz4/robot-mcp) (paquet PyPI `robot-structural-mcp`).

Tout reste sur votre ordinateur : Claude et Robot communiquent en local.

## Ce qu'il vous faut

- **Claude Code**, installé et connecté (extension VS Code, application de bureau ou terminal) ;
- **Windows** avec **Robot Structural Analysis Professional** et une licence active. La connexion a été testée avec la version 2024 ; l'auteur du serveur l'a testée avec la version 2026.

Rien d'autre : le skill installe lui-même `uv`, qui fait tourner le serveur et télécharge Python s'il manque. Il n'y a rien à installer dans Robot.

## À savoir avant de commencer

- **Le serveur est jeune** : un seul auteur, qui le présente comme « en test, mais fonctionnel ». Travaillez toujours sur une **copie** de vos modèles.
- **Les messages des outils sont en espagnol** : Claude vous traduit les résultats.
- **Les vérifications réglementaires intégrées suivent les normes de l'Équateur (NEC) et l'ACI 318-19**, pas les Eurocodes. La lecture du modèle, des résultats et les modifications sont valables quelle que soit votre norme.
- **Lecture seule par défaut** : Claude ne peut ni modifier, ni calculer, ni enregistrer tant que vous n'activez pas l'écriture.

## Installation

### Option A : en plugin (recommandé)

Dans Claude Code, tapez :

```
/plugin marketplace add radjinisrin-spec/robot-connect
/plugin install robot-connect@robot-connect
```

### Option B : à la main

Copiez le dossier `plugins/robot-connect/skills/robot-connect` dans `C:\Users\<votre nom>\.claude\skills\`.

Le fichier `SKILL.md` doit se trouver directement dans `.claude\skills\robot-connect\`.

Dans les deux cas, redémarrez ensuite Claude Code.

## Utilisation

Dites simplement à Claude **« connecter Robot »**, ou tapez `/robot-connect`. Claude vous guide alors étape par étape :

1. il vérifie ce qui est déjà installé, y compris quelle version de Robot sera pilotée si vous en avez plusieurs ;
2. il installe `uv` ;
3. il télécharge le serveur. Si Claude Code lui refuse cette commande, il vous explique comment la lancer vous-même dans un terminal ;
4. il déclare le serveur MCP `robot` à Claude Code, en lecture seule ;
5. vous ouvrez Robot sur une copie d'un modèle calculé, puis vous redémarrez Claude Code ;
6. il teste la connexion avec vous : état de Robot, résumé du projet, résultats maximum. Ensuite, si vous le souhaitez, il active l'écriture.

À l'étape 6, ouvrez une nouvelle conversation et dites « robot-connect, on continue » : Claude reprend là où il s'était arrêté.

## Sécurité

- Lecture seule par défaut ; en mode écriture, chaque modification passe d'abord par un essai à blanc.
- Par défaut, Claude ne peut pas ouvrir Robot lui-même : il se branche seulement sur le Robot déjà ouvert.
- Votre configuration Claude Code est sauvegardée avant d'être modifiée (`~/.claude.json.bak-robot`).

## Si ça ne marche pas

- Robot doit être ouvert, **avec un modèle ouvert**, et dans la version indiquée par le diagnostic.
- Fermez toute boîte de dialogue ouverte dans Robot.
- Relancez le skill : il fait un diagnostic et propose un tableau de dépannage.

## Licence

MIT. robot-structural-mcp garde sa propre licence (Apache-2.0) : il est téléchargé depuis PyPI et n'est pas inclus ici. Robot Structural Analysis et Autodesk sont des marques d'Autodesk. Ce projet n'est ni affilié à Autodesk ni approuvé par Autodesk. Les résultats de dimensionnement doivent toujours être vérifiés par un ingénieur responsable.
