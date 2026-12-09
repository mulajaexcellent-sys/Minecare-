# MineCare — MVP gratuit

Prototype Streamlit de gestion de maintenance industrielle.

## Déploiement depuis un téléphone
1. Téléchargez et décompressez MineCare_MVP.zip.
2. Sur GitHub, créez un dépôt nommé `minecare`.
3. Ajoutez `app.py` et `requirements.txt` à la racine du dépôt (pas le dossier ZIP).
4. Ouvrez https://share.streamlit.io/ et connectez-vous avec GitHub.
5. Choisissez le dépôt `minecare`, la branche `main` et le fichier `app.py`, puis cliquez sur Deploy.

## Lancement local
`pip install -r requirements.txt`
`streamlit run app.py`

## Limites importantes
Prototype de démonstration. Le stockage CSV local n'est pas une base persistante garantie sur l'hébergement cloud. Pour un usage réel, ajouter une base de données persistante, authentification, sauvegardes et contrôle des accès. Les alertes utilisent des seuils d'exemple et ne constituent pas un diagnostic de sécurité ou une prédiction certifiée.
