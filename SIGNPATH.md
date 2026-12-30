# SpeakToFR | Préparation de la signature

Branche locale `preparation-signpath`. Version de travail 1.0.1. Aucune licence nouvelle n’a été appliquée. Les exécutables locaux sont non signés. La version publique 1.0.0 ne bénéficie pas des nouveaux réglages de confidentialité.

## Ce qui reste à confirmer

1. Vérifier la provenance du code et les droits des contributeurs avant toute décision de licence. GPL-3.0-only est uniquement le choix envisagé. Vérifier aussi les icônes, les bibliothèques, les modules Qt et les fichiers redistribués. Les métadonnées des dépendances Python ne constituent pas une vérification des droits sur le paquet final.
2. Tester l’installation, la mise à jour et la désinstallation dans une machine Windows de test, notamment avec un compte standard. Vérifier le refus des deux options réseau, chaque autorisation séparée, les langues, la lecture, les préférences et la réinstallation. Vérifier la présence de la notice et des licences tierces requises avant diffusion.
3. Après autorisation, ajouter la licence retenue et les mentions tierces, publier les sources correspondantes, faire valider les personnes responsables et activer l’authentification multifacteur. Relire les [conditions de la fondation](https://signpath.org/terms) puis déposer la [candidature](https://signpath.org/apply). La fondation décide de l’admission.
4. Si le projet est accepté, faire valider les règles de signature ci-dessous, les publier sur les pages du projet et de téléchargement, puis configurer le connecteur SignPath pour GitHub Actions. Aucun secret ne doit être écrit dans le dépôt.

## Compilation de vérification

Utiliser Python 3.12.8 x64 et Inno Setup 6 sur Windows. Dans PowerShell à la racine du projet, en partant d’un dossier sans environnement virtuel :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -c constraints-build.txt -r requirements.txt -r requirements-dev.txt -r requirements-packaging.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\build_release.ps1
```

Le script local produit `Output\SetupSpeakToFR.exe` **sans signature**. Les numéros de version sont à harmoniser dans SetupSpeakToFR.iss, version_info.txt, PRIVACY.txt, help.html et le contrôle de version du workflow à chaque livraison.

## Code signing policy — projet de texte à valider

Le dépôt de référence est [TREHAND-Christian/SpeakToFR](https://github.com/TREHAND-Christian/SpeakToFR). Les rôles d’auteur, de relecteur et d’approbateur restent à confirmer par le propriétaire du dépôt. Chaque contribution externe doit être relue. Les changements apportés à la compilation et au processus de signature doivent aussi être examinés. Chaque demande de signature doit être approuvée manuellement après contrôle du commit, des tests et des fichiers générés. Seuls les binaires du projet peuvent être soumis. Consulter la [notice de confidentialité](PRIVACY.txt). Le projet ne revendique aucune signature de la fondation à ce stade.

Après acceptation, reprendre la mention et les liens demandés par la fondation et identifier les responsables. Prévoir dans SignPath deux configurations de fichiers ZIP, chacune contenant un seul exécutable à sa racine. Limiter la provenance à ce dépôt, au workflow approuvé et à la branche protégée master. Vérifier les métadonnées réelles, notamment le produit SpeakToFR, l’éditeur déclaré et les versions. Ne pas signer les DLL tierces.

## GitHub Actions — configuration future

Le fichier `.github/workflows/windows.yml` se lance manuellement quand il est présent sur la branche par défaut. Sans option de signature il exécute les tests et produit des fichiers de contrôle non signés. Il ne crée ni tag ni publication. Le runner Windows doit disposer d’Inno Setup 6.

Après acceptation, définir le secret GitHub `SIGNPATH_API_TOKEN` avec les droits de soumission uniquement. Saisir les variables `SIGNPATH_ORGANIZATION_ID`, `SIGNPATH_PROJECT`, `SIGNPATH_POLICY`, `SIGNPATH_APP_CONFIG` et `SIGNPATH_SETUP_CONFIG` fournies par SignPath. Protéger les modifications du workflow et les accès aux secrets. Activer `SIGNPATH_ENABLED=true` seulement après ces contrôles.

Sur master, le mode de signature demande d’abord la signature de SpeakToFR.exe. Après approbation et vérification de la signature, Inno Setup incorpore ce fichier au programme d’installation. Une seconde demande porte sur SetupSpeakToFR.exe. Seul l’artefact final `signed-windows-installer` est destiné à être vérifié avant une publication manuelle. Le désinstalleur généré par Inno Setup reste non signé dans ce modèle. Vérifier avec la fondation la configuration et le certificat attendus avant le premier essai réel.

[Documentation du connecteur GitHub](https://docs.signpath.io/trusted-build-systems/github)
