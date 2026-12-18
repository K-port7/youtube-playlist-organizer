# YouTube Playlist Organizer

🇬🇧 [English](#english) · 🇫🇷 [Français](#français)

---

<img width="700" alt="Capture d’écran" src="https://github.com/user-attachments/assets/317f6ce0-d7de-4853-9b7f-7337f5a69e70" />


## English

A small desktop app (Python + Tkinter) to **reorganize a YouTube playlist by hand**: drag and drop videos, compare with the current order, add videos by ID or link, remove, sort, and apply everything to YouTube in as few API calls as possible.

> The interface and the built-in help are available in **English and French**. The language is chosen automatically at first launch from your system language, and can be changed in the menu **Langue / Language** (the app restarts).

### Why this project?

I listen to music on YouTube almost all the time, so I naturally have a music playlist on YouTube. It contains a lot of songs, and I like to sort it by hand, by preference.

But if you've ever tried to sort a YouTube playlist, you probably know it's a nightmare. YouTube loads videos 50 at a time: to move a song, you have to drag and drop it to the spot you want within the same window, loading 50 at a time, which can take forever. Opening two browser windows doesn't let you do it either (with Spotify, for example, you can put the player on one side and your browser on the other, then drag songs from one window to the other to change their order).

So I looked into it and found out there was a YouTube API, and gave it a try. At first I used the command line (CMD) and made my changes in a text file: not practical at all, and not optimal for the quota. So I tried to make sorting more pleasant, and that made me want to keep improving it, until I had something pretty nice and usable.

Then a question came to mind: I'm surely not the only one who wants to sort YouTube playlists, right? So I made a version for the public. It's not perfect, but it should work (let me know if it doesn't!). That's it!

### Features

- Drag and drop, buttons and keyboard shortcuts (`Ctrl+↑/↓`, `Ctrl+Home/End`, `Ctrl+G`, `Ctrl+Z`, `Ctrl+S`, `Del`…) to reorder.
- **Reference list** on the left (current order on YouTube, read-only) next to the list you edit: drag from the left to place a video where you want, with a ghost under the cursor and an insertion bar.
- Add videos by **ID or link**; the title is fetched automatically. Remove videos (nothing is sent until you click *Apply*).
- Sort by title, date added or channel/artist; search and select all matches at once.
- Automatic spotting of **duplicates**, **unavailable** (deleted/private) videos, videos to add and moved videos, with ◀ ▶ buttons to jump between them.
- **Saved orders**: automatic backup before each *Apply* and before a sort, plus manual saves; restore later (videos added since go to the end).
- Minimal API usage: only the videos that really need to move are moved. If the daily quota runs out, your changes are kept and you resume the next day.
- **Quota estimate** in the status bar.
- Several Google accounts / several playlists. Import/export an order as a text file.
- Interface in English and French (easy to translate, see below).

### Install

1. Install **Python 3.9+** (on Windows, from [python.org](https://www.python.org/downloads/); Tkinter is included. On Linux: `sudo apt install python3-tk`).
2. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the app: double-click `Organiser_playlist.pyw` (Windows), or `python Organiser_playlist.pyw`.

> Developed and used on Windows. It should work on macOS/Linux, but this is untested.

### First-time setup (about 10 minutes, once)

You need your **own** free access to the YouTube Data API. The app shows a step-by-step guide on first launch (button **`? Help`**, tab *Getting started*, language switch at the top). In short:

1. In the [Google Cloud console](https://console.cloud.google.com/), create a project and enable **YouTube Data API v3**.
2. In **Google Auth platform**: configure the consent screen (audience *External*), add your Gmail as a test user, then click **Publish app** (otherwise Google signs you out every 7 days; no verification is needed for personal use).
3. Add the scope `https://www.googleapis.com/auth/youtube.force-ssl` (*Data Access*).
4. In **Clients**, create a client of type **Desktop app** and download the JSON file.
5. In the app: *Add my account* → pick the JSON file → sign in in the browser. If Google says the app is not verified: *Advanced* → *Go to …*.

### Add a language

All texts are written in French in the code and go through `tr()`. To add a language, copy the `"en"` dictionary in `TRANSLATIONS` (top of `Organiser_playlist.pyw`), translate the values, add the language to `LANGUAGES`, and translate the `HELP` guide. Pull requests are welcome.

### Quota

YouTube gives each Google Cloud project **10,000 units per day** (reset at midnight Pacific Time). Reading costs 1 unit, but **every added, moved or removed video costs 50 units** (≈ 200 changes per day). The counter in the status bar is a **local estimate** (the API does not report the remaining quota): the exact value is on the *Quotas* page of the Google Cloud console.

### Security — please read

Never share or commit these files; they give access to your YouTube account (they are already in `.gitignore`):
`credentials.json` / `client_secret*.json`, the `comptes/` folder (contains `token.json`), `config.json`.

### Build a standalone `.exe` (optional, Windows)

```
pip install pyinstaller
pyinstaller --noconsole --onefile Organiser_playlist.pyw
```

The executable is created in `dist/`. Some antivirus programs flag PyInstaller executables by mistake.

### Disclaimer

Not affiliated with, endorsed by or sponsored by YouTube or Google. YouTube is a trademark of Google LLC. Use at your own risk; the app edits your playlists (backups of the previous order are saved automatically before applying changes).

### Support

If this tool saves you time, you can buy me a coffee: [ko-fi.com/kportcode](https://ko-fi.com/kportcode). Entirely optional, the app is and stays free.

### License

[MIT](LICENSE) © 2026 K-port. Free to use, modify and share, including commercially, as long as the copyright notice is kept.

---

## Français

Une petite application de bureau (Python + Tkinter) pour **réorganiser à la main une playlist YouTube** : glisser-déposer des vidéos, comparer avec l'ordre actuel, ajouter des vidéos par ID ou lien, retirer, trier, puis tout appliquer sur YouTube avec le moins d'appels API possible.

> L'interface et l'aide intégrée existent en **français et en anglais**. La langue est choisie automatiquement au premier lancement d'après celle du système, et se change dans le menu **Langue / Language** (le programme redémarre).

### Pourquoi ce projet ?

J'écoute de la musique sur YouTube quasiment tout le temps, donc j'ai naturellement une playlist musicale sur YouTube. Elle contient beaucoup de morceaux, et j'aime la trier à la main, par préférence.

Mais si vous avez déjà essayé de trier une playlist YouTube, vous savez sûrement que c'est un calvaire. YouTube charge les vidéos par 50 : pour déplacer un morceau, il faut le glisser-déposer à l'endroit voulu dans la même fenêtre, en chargeant les vidéos 50 par 50, ce qui peut être très long. Ouvrir deux fenêtres de navigateur ne permet pas de le faire non plus (avec Spotify, par exemple, on peut mettre le lecteur d'un côté et le navigateur de l'autre, puis glisser ses morceaux d'une fenêtre à l'autre pour changer leur ordre).

Alors je me suis renseigné et j'ai découvert qu'il existait une API YouTube. J'ai tenté le coup. Au début, je passais par la ligne de commande (CMD) et je faisais mes modifications dans un fichier texte : pas pratique du tout, et pas optimal pour le quota. J'ai donc essayé de rendre le tri plus agréable, et ça m'a donné envie de continuer à l'améliorer, jusqu'à obtenir un outil plutôt sympa et utilisable.

Puis une question m'est venue : je ne suis sûrement pas le seul à vouloir trier mes playlists YouTube ? J'ai donc fait une version pour le public. Elle n'est pas parfaite, mais normalement elle fonctionne (sinon, vous me le direz !). Voilà voilà.

### Fonctionnalités

- Glisser-déposer, boutons et raccourcis clavier (`Ctrl+↑/↓`, `Ctrl+Début/Fin`, `Ctrl+G`, `Ctrl+Z`, `Ctrl+S`, `Suppr`…).
- **Liste de référence** à gauche (ordre actuel sur YouTube, lecture seule) à côté de la liste que tu modifies : on glisse de gauche à droite pour placer une vidéo, avec un cadre sous le curseur et une barre d'insertion.
- Ajout de vidéos par **ID ou lien** (le titre est récupéré tout seul). Retrait de vidéos (rien n'est envoyé avant d'appliquer).
- Tri par titre, date d'ajout ou chaîne / artiste ; recherche et sélection de tous les résultats.
- Repérage automatique des **doublons**, des vidéos **indisponibles** (supprimées / privées), des vidéos à ajouter et déplacées, avec des boutons ◀ ▶ pour passer de l'une à l'autre.
- **Ordres enregistrés** : sauvegarde automatique avant chaque application et avant un tri, plus sauvegardes manuelles ; restauration possible (les vidéos ajoutées depuis vont à la fin).
- Appels API minimaux : seules les vidéos qui doivent vraiment bouger sont déplacées. Si le quota quotidien est atteint, tes modifications sont conservées et tu reprends le lendemain.
- **Estimation du quota** dans la barre du bas.
- Plusieurs comptes Google / plusieurs playlists. Import / export d'un ordre en fichier texte.
- Interface en français et en anglais (facile à traduire, voir plus bas).

### Installation

1. Installe **Python 3.9+** (sous Windows depuis [python.org](https://www.python.org/downloads/) ; Tkinter est inclus. Sous Linux : `sudo apt install python3-tk`).
2. Installe les dépendances :
   ```
   pip install -r requirements.txt
   ```
3. Lance l'application : double-clic sur `Organiser_playlist.pyw` (Windows), ou `python Organiser_playlist.pyw`.

> Développé et utilisé sous Windows. Devrait fonctionner sous macOS / Linux, mais ce n'est pas testé.

### Première configuration (environ 10 minutes, une seule fois)

Il te faut **ton propre** accès gratuit à l'API YouTube Data. L'application affiche un guide pas à pas au premier lancement (bouton **`? Aide`**, onglet *Démarrage*, changement de langue en haut). En résumé :

1. Dans la [console Google Cloud](https://console.cloud.google.com/), crée un projet et active **YouTube Data API v3**.
2. Dans **Google Auth platform** : configure l'écran de consentement (public *Externe*), ajoute ton Gmail comme utilisateur test, puis clique sur **Publier l'application** (sinon Google te déconnecte tous les 7 jours ; aucune validation n'est nécessaire pour un usage personnel).
3. Ajoute le niveau d'accès `https://www.googleapis.com/auth/youtube.force-ssl` (*Accès aux données*).
4. Dans **Clients**, crée un client de type **Application de bureau** et télécharge le fichier JSON.
5. Dans l'application : *Ajouter mon compte* → choisis le fichier JSON → connecte-toi dans le navigateur. Si Google indique que l'application n'est pas validée : *Paramètres avancés* → *Accéder à …*.

### Ajouter une langue

Tous les textes sont écrits en français dans le code et passent par `tr()`. Pour ajouter une langue, copie le dictionnaire `"en"` de `TRANSLATIONS` (en haut de `Organiser_playlist.pyw`), traduis les valeurs, ajoute la langue dans `LANGUAGES` et traduis le guide `HELP`. Les contributions sont bienvenues.

### Quota

YouTube accorde à chaque projet Google Cloud **10 000 unités par jour** (remise à zéro à minuit, heure du Pacifique, soit 9h en France). Lire coûte 1 unité, mais **chaque vidéo ajoutée, déplacée ou retirée coûte 50 unités** (≈ 200 modifications par jour). Le compteur de la barre du bas est une **estimation locale** (l'API ne fournit pas le quota restant) : la valeur exacte est sur la page *Quotas* de la console Google Cloud.

### Sécurité — à lire

Ne partage et ne publie jamais ces fichiers : ils donnent accès à ton compte YouTube (ils sont déjà dans `.gitignore`) :
`credentials.json` / `client_secret*.json`, le dossier `comptes/` (contient `token.json`), `config.json`.

### Créer un `.exe` autonome (facultatif, Windows)

```
pip install pyinstaller
pyinstaller --noconsole --onefile Organiser_playlist.pyw
```

L'exécutable est créé dans `dist/`. Certains antivirus signalent à tort les exécutables PyInstaller.

### Avertissement

Projet sans lien avec YouTube ni Google, non approuvé ni parrainé par eux. YouTube est une marque de Google LLC. Utilisation à tes risques : l'application modifie tes playlists (l'ancien ordre est sauvegardé automatiquement avant d'appliquer les changements).

### Soutien

Si cet outil te fait gagner du temps, tu peux m'offrir un café : [ko-fi.com/kportcode](https://ko-fi.com/kportcode). Totalement facultatif, l'application est et reste gratuite.

### Licence

[MIT](LICENSE) © 2026 K-port. Libre d'utilisation, de modification et de partage, y compris commercial, tant que la mention de copyright est conservée.
