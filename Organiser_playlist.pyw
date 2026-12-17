# Copyright (c) 2026 K-port
# SPDX-License-Identifier: MIT
"""
Organiser une playlist YouTube - interface graphique.

Lancement : double-clic sur ce fichier (l'extension .pyw n'ouvre pas d'invite de commandes).
Les comptes, la configuration et les connexions sont rangés à côté du programme
(config.json et dossier "comptes").
"""
import os
import re
import sys
import json
import time
import queue
import shutil
import socket
import ssl
import subprocess
import threading
import traceback
import webbrowser
from bisect import bisect_left
from collections import Counter
from datetime import datetime, timedelta, timezone
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

# ----------------------------------------------------------------------------
# Langue de l'interface. Les textes du programme sont écrits en français et passent par tr() :
# pour ajouter une langue, ajouter un dictionnaire dans TRANSLATIONS (clé = texte français)
# et son nom dans LANGUAGES. Un texte sans traduction reste en français.
# ----------------------------------------------------------------------------
BASE_DIR = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
LANGUAGES = {"fr": "Français", "en": "English"}

TRANSLATIONS = {
    "en": {
        "Bibliothèques manquantes": "Missing libraries",
        "Ouvre une invite de commandes une seule fois et tape :\n\npip install google-api-python-client google-auth-oauthlib": "Open a command prompt once and type:\n\npip install google-api-python-client google-auth-oauthlib",
        "Quota API atteint": "API quota reached",
        "Chargement de la playlist… {0} vidéos": "Loading the playlist… {0} videos",
        "Retrait": "Removing",
        "Déplacement": "Moving",
        "Ajout": "Adding",
        "Terminé": "Done",
        "Titre A → Z": "Title A → Z",
        "Titre Z → A": "Title Z → A",
        "Date d'ajout : anciennes d'abord": "Date added: oldest first",
        "Date d'ajout : récentes d'abord": "Date added: newest first",
        "Chaîne / artiste A → Z": "Channel / artist A → Z",
        "Doublons": "Duplicates",
        "Indisponibles": "Unavailable",
        "À ajouter": "To add",
        "Déplacées": "Moved",
        "Organiser une playlist YouTube": "YouTube Playlist Organizer",
        "Importer un ordre depuis un fichier texte…": "Import an order from a text file…",
        "Exporter la liste actuelle…": "Export the current list…",
        "Quitter": "Quit",
        "Enregistrer l'ordre actuel…    Ctrl+S": "Save the current order…    Ctrl+S",
        "Restaurer un ordre enregistré…": "Restore a saved order…",
        "Ajouter un compte…": "Add an account…",
        "Oublier le compte actuel…": "Forget the current account…",
        "Liste de référence à gauche (ordre actuel sur YouTube)": "Reference list on the left (current order on YouTube)",
        "Fichier": "File",
        "Affichage": "View",
        "Ordre": "Order",
        "Compte": "Account",
        "Guide : obtenir l'accès à l'API YouTube…": "Guide: getting access to the YouTube API…",
        "Questions fréquentes…": "Frequently asked questions…",
        "Quota : comment ça marche…": "Quota: how it works…",
        "Modifier la limite de quota quotidienne…": "Change the daily quota limit…",
        "Aide": "Help",
        "Compte :": "Account:",
        "Playlist :": "Playlist:",
        "Charger": "Load",
        "? Aide": "? Help",
        "Choisis une de tes playlists, ou colle un lien / un ID de playlist.": "Pick one of your playlists, or paste a playlist link / ID.",
        "Ajouter (ID ou lien) :": "Add (ID or link):",
        "Ajouter": "Add",
        "Tout sélectionner": "Select all",
        "Suivant": "Next",
        "Rechercher :": "Search:",
        "Référence : ordre actuel sur YouTube (lecture seule)": "Reference: current order on YouTube (read-only)",
        "N°": "No.",
        "Nouvelle place": "New place",
        "Titre": "Title",
        "Liste modifiée : c'est elle qui sera appliquée": "Edited list: this is the one that will be applied",
        "État": "Status",
        "Liste de référence à gauche": "Reference list on the left",
        "Déplacer la sélection": "Move the selection",
        "▲ Monter   (Ctrl+↑)": "▲ Move up   (Ctrl+↑)",
        "▼ Descendre   (Ctrl+↓)": "▼ Move down   (Ctrl+↓)",
        "⤒ Au début   (Ctrl+Début)": "⤒ To the start   (Ctrl+Home)",
        "⤓ À la fin   (Ctrl+Fin)": "⤓ To the end   (Ctrl+End)",
        "Liste": "List",
        "Trier toute la liste par…  ▾": "Sort the whole list by…  ▾",
        "↶ Annuler   (Ctrl+Z)": "↶ Undo   (Ctrl+Z)",
        "Repérer": "Spot",
        "Attention": "Caution",
        "✖ Retirer   (Suppr)": "✖ Remove   (Del)",
        "Appliquer sur YouTube": "Apply to YouTube",
        "Veuillez patienter…": "Please wait…",
        "\n\nTes modifications sont conservées : relance « Appliquer sur YouTube » (même après avoir fermé le programme, elles seront proposées au rechargement de la playlist).": "\n\nYour changes are kept: click « Apply to YouTube » again (even after closing the program, they will be offered again when the playlist is reloaded).",
        "Quota YouTube atteint": "YouTube quota reached",
        "Le quota quotidien de l'API est atteint après {0}/{1} opérations.\nIl est remis à zéro vers 9h (heure de France).{2}": "The API daily quota was reached after {0}/{1} operations.\nIt resets at midnight Pacific Time (9 am in France).{2}",
        "Le quota quotidien de l'API est atteint. Réessaie vers 9h (heure de France).": "The API daily quota has been reached. Try again after it resets (midnight Pacific Time, 9 am in France).",
        "Playlist ou vidéo introuvable. Vérifie l'ID et que la playlist appartient bien à ce compte.": "Playlist or video not found. Check the ID and that the playlist really belongs to this account.",
        "La connexion à YouTube a été coupée (erreur réseau, après plusieurs essais).\n\nCauses fréquentes : un antivirus ou pare-feu qui analyse les connexions sécurisées, un VPN / proxy, ou une connexion Wi-Fi instable.\nRéessaie ; si ça persiste, désactive temporairement le VPN ou l'analyse HTTPS de l'antivirus.": "The connection to YouTube was cut (network error, after several attempts).\n\nCommon causes: an antivirus or firewall that scans secure connections, a VPN / proxy, or an unstable Wi-Fi connection.\nTry again; if it persists, temporarily turn off the VPN or the antivirus HTTPS scanning.",
        "Erreur": "Error",
        "Connexion à YouTube… (une page de navigateur peut s'ouvrir)": "Connecting to YouTube… (a browser page may open)",
        "Récupération de tes playlists…": "Fetching your playlists…",
        "Connexion à YouTube…": "Connecting to YouTube…",
        "Connecté. Choisis une playlist puis clique sur « Charger ».": "Connected. Pick a playlist then click « Load ».",
        "Modifications non appliquées": "Unapplied changes",
        "Changer de compte et perdre les modifications en cours ?": "Switch account and lose the current changes?",
        "Ajouter un compte": "Add an account",
        "As-tu déjà le fichier JSON de l'accès API (« credentials.json » ou « client_secret_….json ») ?\n\nOui : tu le choisis maintenant, puis une page de navigateur s'ouvre pour te connecter à YouTube.\nNon : j'ouvre le guide pas à pas pour l'obtenir.": "Do you already have the JSON file of the API access (« credentials.json » or « client_secret_….json »)?\n\nYes: you pick it now, then a browser page opens so you can sign in to YouTube.\nNo: I open the step-by-step guide to get it.",
        "Choisir credentials.json": "Choose credentials.json",
        "Fichier JSON": "JSON file",
        "Tous": "All",
        "Nom du compte": "Account name",
        "Donne un nom à ce compte (ex : Perso) :": "Give this account a name (e.g. Personal):",
        "Compte {0}": "Account {0}",
        "Nom déjà utilisé": "Name already used",
        "Un compte porte déjà ce nom.": "An account already has this name.",
        "Oublier ce compte": "Forget this account",
        "Oublier le compte « {0} » ?\nSes fichiers de connexion locaux seront supprimés (tes playlists YouTube ne sont pas touchées).": "Forget the account « {0} »?\nIts local sign-in files will be deleted (your YouTube playlists are not touched).",
        "Pas de connexion": "Not connected",
        "Ajoute ou sélectionne d'abord un compte.": "Add or select an account first.",
        "Choisis une playlist dans la liste ou colle son lien / son ID.": "Pick a playlist from the list or paste its link / ID.",
        "Charger cette playlist et perdre les modifications en cours ?": "Load this playlist and lose the current changes?",
        "Chargement de la playlist…": "Loading the playlist…",
        "Vidéos non renvoyées par YouTube": "Videos not returned by YouTube",
        "YouTube annonce {0} vidéos dans cette playlist, mais n'en a renvoyé que {1}.\n\nLes vidéos supprimées, privées ou bloquées ne sont pas toujours renvoyées : elles restent dans la playlist mais n'apparaissent pas ici.\nLes positions appliquées peuvent alors être légèrement décalées.": "YouTube announces {0} videos in this playlist, but only returned {1}.\n\nDeleted, private or blocked videos are not always returned: they stay in the playlist but do not appear here.\nThe positions applied may then be slightly shifted.",
        "Modifications en attente": "Pending changes",
        "Une précédente application n'a pas pu aller jusqu'au bout.\nReprendre ces modifications là où elles en étaient ?": "A previous apply did not complete.\nResume these changes where they left off?",
        "Déplacée": "Moved",
        "Doublon": "Duplicate",
        "Indisponible": "Unavailable",
        "Aucun compte : menu Compte ▸ Ajouter un compte…": "No account: menu Account ▸ Add an account…",
        "Choisis une playlist puis clique sur « Charger ».": "Pick a playlist then click « Load ».",
        "{0} vidéos": "{0} videos",
        "YouTube en annonce {0}": "YouTube announces {0}",
        "⚠ {0} doublon(s)": "⚠ {0} duplicate(s)",
        "⚠ {0} indisponible(s)": "⚠ {0} unavailable",
        "{0} à ajouter": "{0} to add",
        "{0} déplacée(s)": "{0} moved",
        "{0} à retirer": "{0} to remove",
        "modifications non appliquées": "unapplied changes",
        "Nouvelle position (1 à {0}) :": "New position (1 to {0}):",
        "Avant tri : {0}": "Before sort: {0}",
        "Aucun résultat pour « {0} »": "No results for « {0} »",
        "Aucune vidéo dans « {0} ».": "No videos in « {0} ».",
        "{0} : {1} sur {2}": "{0}: {1} of {2}",
        "{0} vidéo(s) sélectionnée(s) : déplace-les ensemble (glisser-déposer, Ctrl+↑/↓, « À la fin »…).": "{0} video(s) selected: move them together (drag and drop, Ctrl+↑/↓, « To the end »…).",
        "Ouvrir la vidéo sur YouTube": "Open the video on YouTube",
        "Retirer de la playlist": "Remove from the playlist",
        "{0}\n+ {1} autre{2} vidéo{3}": "{0}\n+ {1} more video{3}",
        "retirée": "removed",
        "Cette vidéo a été retirée de la liste de droite : glisse-la pour la remettre.": "This video was removed from the right list: drag it to put it back.",
        "Ajouter une vidéo": "Add a video",
        "Charge d'abord une playlist.": "Load a playlist first.",
        "Non reconnu": "Not recognized",
        "Ces éléments ne sont ni un ID ni un lien YouTube :\n": "These items are neither an ID nor a YouTube link:\n",
        "Déjà présentes": "Already present",
        "Déjà dans la playlist (ignorées) :\n": "Already in the playlist (ignored):\n",
        "Récupération des titres…": "Fetching the titles…",
        "Vidéo introuvable": "Video not found",
        "Ces vidéos n'existent pas ou sont privées :\n": "These videos do not exist or are private:\n",
        "Importer": "Import",
        "Fichier d'ordre (ex : newplaylist.txt)": "Order file (e.g. newplaylist.txt)",
        "Texte": "Text",
        "Vidéos absentes de la playlist": "Videos missing from the playlist",
        "{0} vidéo(s) du fichier ne sont pas dans la playlist.\nLes ajouter ?": "{0} video(s) from the file are not in the playlist.\nAdd them?",
        " · {0} absentes du fichier (placées à la fin)": " · {0} missing from the file (placed at the end)",
        "Exporter la liste": "Export the list",
        "Appliquer": "Apply",
        "Aucune modification à appliquer.": "No changes to apply.",
        "Comparaison avec la playlist en ligne…": "Comparing with the online playlist…",
        "La playlist en ligne est déjà dans cet état.": "The online playlist is already in this state.",
        "• {0} vidéo(s) à ajouter": "• {0} video(s) to add",
        "• {0} déplacement(s)": "• {0} move(s)",
        "• {0} vidéo(s) à RETIRER de la playlist": "• {0} video(s) to REMOVE from the playlist",
        "({0} vidéo(s) de ta liste n'existent plus en ligne : ignorées)": "({0} video(s) of your list no longer exist online: ignored)",
        "({0} vidéo(s) ajoutée(s) ailleurs : conservées à la fin)": "({0} video(s) added elsewhere: kept at the end)",
        "\n\nCela dépasse ce qu'il te reste aujourd'hui : le programme s'arrêtera quand le quota sera atteint, puis tu pourras reprendre après la remise à zéro (minuit heure du Pacifique, 9h en France).": "\n\nThis is more than what you have left today: the program will stop when the quota is reached, then you can resume after the reset (midnight Pacific Time, 9 am in France).",
        "\n\nCoût estimé : {0} unités. Il te reste environ {1} sur {2} aujourd'hui (estimation).{3}\n\nContinuer ?": "\n\nEstimated cost: {0} units. You have about {1} of {2} left today (estimate).{3}\n\nContinue?",
        "Avant application": "Before apply",
        "Application des modifications…": "Applying the changes…",
        "La playlist a été mise à jour.": "The playlist has been updated.",
        "Enregistrer l'ordre": "Save the order",
        "Nom de cet ordre :": "Name of this order:",
        "Ordre du ": "Order of ",
        "Ordre « {0} » enregistré ({1} vidéos).": "Order « {0} » saved ({1} videos).",
        "Restaurer un ordre": "Restore an order",
        "Aucun ordre enregistré pour cette playlist.\n\nUn ordre est enregistré automatiquement avant chaque « Appliquer », ou à la demande avec Ordre ▸ Enregistrer l'ordre actuel.": "No saved order for this playlist.\n\nAn order is saved automatically before each « Apply to YouTube », or on demand with Order ▸ Save the current order.",
        "Choisis l'ordre à restaurer (rien n'est envoyé à YouTube avant « Appliquer ») :": "Pick the order to restore (nothing is sent to YouTube before « Apply to YouTube »):",
        "Supprimer": "Delete",
        "Supprimer cet ordre enregistré ?": "Delete this saved order?",
        "Restaurer": "Restore",
        "Fermer": "Close",
        "Ordre « {0} » restauré. Il n'est pas encore appliqué sur YouTube.": "Order « {0} » restored. It is not yet applied to YouTube.",
        "• {0} vidéo(s) ajoutée(s) depuis cet enregistrement : placées à la fin.": "• {0} video(s) added since this save: placed at the end.",
        "• {0} vidéo(s) de l'enregistrement ne sont plus dans la playlist : ignorées.": "• {0} video(s) of the saved order are no longer in the playlist: ignored.",
        "Ordre restauré": "Order restored",
        "Quota estimé : {0} / {1}": "Estimated quota: {0} / {1}",
        "Limite de quota": "Quota limit",
        "Quota quotidien de ton projet Google (10 000 par défaut) :": "Daily quota of your Google project (10,000 by default):",
        "Une opération est en cours. Quitter quand même ?": "An operation is in progress. Quit anyway?",
        "Des modifications ne sont pas appliquées. Quitter quand même ?": "Some changes are not applied. Quit anyway?",
        "<sans titre>": "<untitled>",
        "{0} : {1}": "{0}: {1}",
        "Soutenir le projet…": "Support the project…",
        "Langue": "Language",
        "Changer la langue redémarre le programme.\nLes modifications non appliquées seront perdues. Continuer ?": "Changing the language restarts the program.\nUnapplied changes will be lost. Continue?",
        "Redémarre le programme pour appliquer la langue.": "Restart the program to apply the language.",
    },
}


def _detect_language():
    try:
        import locale
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            code = locale.getdefaultlocale()[0] or ""
    except Exception:
        code = ""
    return "fr" if code.lower().startswith("fr") else "en"


def _read_language():
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            lang = json.load(f).get("lang")
    except (OSError, ValueError, AttributeError):
        lang = None
    return lang if lang in LANGUAGES else _detect_language()


LANG = _read_language()


def tr(text, *args):
    """Traduit un texte (clé = texte français) ; {0}, {1}… sont remplacés par args."""
    if LANG != "fr":
        text = TRANSLATIONS.get(LANG, {}).get(text, text)
    return text.format(*args) if args else text


try:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.auth.exceptions import RefreshError
    from google.oauth2.credentials import Credentials
    import httplib2
except ImportError:
    _root = tk.Tk()
    _root.withdraw()
    messagebox.showerror(
        tr("Bibliothèques manquantes"),
        tr("Ouvre une invite de commandes une seule fois et tape :\n\npip "
           "install google-api-python-client google-auth-oauthlib"))
    sys.exit(1)

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
ACCOUNTS_DIR = os.path.join(BASE_DIR, "comptes")
APP_VERSION = "1.0.0"
SUPPORT_URL = "https://ko-fi.com/kportcode"  # lien de soutien ; laisser vide ("") pour masquer l'entrée du menu
UNIT_COST = 50        # coût API d'un ajout / déplacement / suppression
DAILY_QUOTA = 10000   # quota quotidien par défaut de l'API YouTube
ORDERS_KEEP_AUTO = 20  # nombre de sauvegardes automatiques d'ordre conservées par playlist
UNAVAILABLE_TITLES = {"deleted video", "private video", "vidéo supprimée", "vidéo privée",
                      "video supprimée", "video privée", "deleted video.", "private video."}


def load_config():
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        cfg = {}
    cfg.setdefault("accounts", {})
    cfg.setdefault("last_account", None)
    return cfg


def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def safe_name(name):
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()


# ----------------------------------------------------------------------------
# API YouTube (sans interface)
# ----------------------------------------------------------------------------
class QuotaError(Exception):
    def __init__(self, done=0, total=0):
        super().__init__(tr("Quota API atteint"))
        self.done, self.total = done, total


# Erreurs réseau passagères (ex. WinError 10053 : connexion coupée, souvent une connexion
# restée ouverte trop longtemps ou un antivirus / VPN qui l'interrompt)
NET_ERRORS = (ConnectionError, TimeoutError, socket.timeout, ssl.SSLError, httplib2.HttpLib2Error)


def pacific_date_from_utc(utc):
    """Date à Los Angeles pour un instant UTC (règles de l'heure d'été américaine)."""
    def nth_sunday(month, n):
        d = datetime(utc.year, month, 1, tzinfo=timezone.utc)
        return d + timedelta(days=(6 - d.weekday()) % 7, weeks=n - 1)
    start = nth_sunday(3, 2).replace(hour=10)  # 2 h locales (heure d'hiver) = 10 h UTC
    end = nth_sunday(11, 1).replace(hour=9)    # 2 h locales (heure d'été) = 9 h UTC
    offset = -7 if start <= utc < end else -8
    return (utc + timedelta(hours=offset)).date().isoformat()


def pacific_today():
    """Le quota YouTube est remis à zéro à minuit, heure du Pacifique."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
    except Exception:  # Windows sans le paquet tzdata
        return pacific_date_from_utc(datetime.now(timezone.utc))


QUOTA_PATH = os.path.join(BASE_DIR, "quota.json")


class QuotaTracker:
    """
    Estimation locale du quota consommé aujourd'hui. L'API ne fournit pas le quota restant :
    on additionne donc le coût des appels faits par ce programme (valeur exacte : page « Quotas »
    de la console Google Cloud). Le compteur est propre à chaque projet Google Cloud.
    """
    def __init__(self, path):
        self.path, self.lock, self.version = path, threading.Lock(), 0
        self.key, self.limit = "?", DAILY_QUOTA
        try:
            with open(path, encoding="utf-8") as f:
                self.data = json.load(f)
            if not isinstance(self.data, dict):
                self.data = {}
        except (OSError, ValueError):
            self.data = {}

    def _entry(self):
        today = pacific_today()
        e = self.data.get(self.key)
        if not isinstance(e, dict) or e.get("day") != today:  # nouveau jour : remise à zéro
            e = {"day": today, "used": 0}
            self.data[self.key] = e
        return e

    def _changed(self):
        self.version += 1
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f)
        except OSError:
            pass

    def set_project(self, key, limit=None):
        with self.lock:
            self.key = key or "?"
            if limit:
                self.limit = int(limit)
            self._entry()
            self._changed()

    def add(self, units):
        with self.lock:
            self._entry()["used"] += units
            self._changed()

    def mark_exhausted(self):
        with self.lock:
            e = self._entry()
            e["used"] = max(e["used"], self.limit)
            self._changed()

    def used(self):
        with self.lock:
            return self._entry()["used"]

    def remaining(self):
        return max(0, self.limit - self.used())


QUOTA = QuotaTracker(QUOTA_PATH)


def request_cost(request):
    """Coût en unités : 50 pour ajouter / modifier / supprimer, 1 pour lire."""
    method = getattr(request, "methodId", "") or ""
    verb = str(getattr(request, "method", "GET")).upper()  # sécurité : toute écriture HTTP coûte 50
    return 50 if method.endswith((".insert", ".update", ".delete")) or verb in ("POST", "PUT", "PATCH", "DELETE") else 1


def project_key(account_dir):
    """Identifiant du projet Google Cloud (début du client_id) : le quota est partagé par projet."""
    try:
        with open(os.path.join(account_dir, "credentials.json"), encoding="utf-8") as f:
            data = json.load(f)
        cid = (data.get("installed") or data.get("web") or {}).get("client_id", "")
        return cid.split("-")[0] or os.path.basename(account_dir)
    except (OSError, ValueError, AttributeError):
        return os.path.basename(account_dir)


def call(request):
    """Exécute une requête avec plusieurs essais en cas d'erreur temporaire (serveur ou réseau)."""
    for attempt in range(5):
        last = attempt == 4
        try:
            result = request.execute()
            QUOTA.add(request_cost(request))
            return result
        except HttpError as e:
            if "quotaExceeded" in str(e):
                QUOTA.mark_exhausted()
                raise QuotaError()
            QUOTA.add(1)  # une requête refusée coûte au moins 1 unité
            if e.resp.status in (409, 500, 503) and not last:
                time.sleep(3)
                continue
            raise
        except NET_ERRORS:
            if last:
                raise
            time.sleep(2 * (attempt + 1))


def get_service(account_dir):
    cred_path = os.path.join(account_dir, "credentials.json")
    token_path = os.path.join(account_dir, "token.json")
    creds = None

    if os.path.exists(token_path):
        try:
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        except Exception:
            creds = None

    if creds and not creds.valid:
        if creds.refresh_token:
            try:
                creds.refresh(Request())
            except RefreshError:
                creds = None
        else:
            creds = None

    if not creds:
        flow = InstalledAppFlow.from_client_secrets_file(cred_path, SCOPES)
        creds = flow.run_local_server(port=0)

    with open(token_path, "w", encoding="utf-8") as f:
        f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def list_my_playlists(yt):
    """Retourne [(id, titre, libellé affiché, nombre de vidéos annoncé)]. Les libellés sont uniques."""
    raw = []
    req = yt.playlists().list(part="snippet,contentDetails", mine=True, maxResults=50)
    while req:
        resp = call(req)
        for p in resp.get("items", []):
            raw.append((p["id"], p["snippet"]["title"], p.get("contentDetails", {}).get("itemCount")))
        req = yt.playlists().list_next(req, resp)
    labels = [f"{t} ({n})" if n is not None else t for _, t, n in raw]
    out = []
    for (pid, title, n), label in zip(raw, labels):
        if labels.count(label) > 1:
            label += f" [{pid[-4:]}]"
        out.append((pid, title, label, n))
    return out


def new_item(video_id, title, playlist_item_id=None, new=False, added="", channel=""):
    return {"video_id": video_id, "title": title, "playlist_item_id": playlist_item_id,
            "new": new, "added": added, "channel": channel}


def fetch_playlist(yt, playlist_id, report=None, info=None):
    items = []
    req = yt.playlistItems().list(part="snippet", playlistId=playlist_id, maxResults=50)
    while req:
        resp = call(req)
        if info is not None:
            info["total"] = resp.get("pageInfo", {}).get("totalResults")
        for it in resp.get("items", []):
            sn = it["snippet"]
            items.append(new_item(sn["resourceId"]["videoId"], sn.get("title", tr("<sans titre>")), it["id"],
                                  added=sn.get("publishedAt", ""), channel=sn.get("videoOwnerChannelTitle", "")))
        if report:
            report(tr("Chargement de la playlist… {0} vidéos", len(items)))
        req = yt.playlistItems().list_next(req, resp)
    return items


def fetch_item_count(yt, playlist_id):
    """Nombre de vidéos annoncé par YouTube pour la playlist, relu à chaque chargement (1 unité de quota)."""
    try:
        resp = call(yt.playlists().list(part="contentDetails", id=playlist_id))
        return resp["items"][0]["contentDetails"]["itemCount"]
    except (KeyError, IndexError):
        return None


CHANNELS = {}  # chaîne de chaque vidéo récupérée (pour trier aussi les vidéos ajoutées)


def fetch_titles(yt, ids):
    found = {}
    for i in range(0, len(ids), 50):
        resp = call(yt.videos().list(part="snippet", id=",".join(ids[i:i + 50])))
        for v in resp.get("items", []):
            found[v["id"]] = v["snippet"]["title"]
            CHANNELS[v["id"]] = v["snippet"].get("channelTitle", "")
    return found


ID_IN_URL = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})")
RAW_ID = re.compile(r"[A-Za-z0-9_-]{11}")


def extract_video_ids(text):
    """Accepte des IDs ou des liens YouTube séparés par espaces, virgules ou retours à la ligne."""
    ids, bad = [], []
    for tok in re.split(r"[\s,;]+", text.strip()):
        if not tok:
            continue
        m = ID_IN_URL.search(tok)
        cand = m.group(1) if m else tok
        if RAW_ID.fullmatch(cand):
            if cand not in ids:
                ids.append(cand)
        else:
            bad.append(tok)
    return ids, bad


def parse_playlist_id(text):
    text = text.strip()
    m = re.search(r"[?&]list=([A-Za-z0-9_-]+)", text)
    if m:
        return m.group(1)
    return text if re.fullmatch(r"[A-Za-z0-9_-]{10,}", text) else None


def read_order_file(path):
    ids = []
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if line:
                ids.append(line.split("|")[0].strip())
    return ids


def arrange(items, ids, titles=None):
    """
    Réordonne items selon la liste d'IDs. Les vidéos absentes de ids vont à la fin.
    Un ID absent de la playlist est ajouté comme nouvelle vidéo s'il figure dans titles, sinon ignoré.
    Retourne (nouvelle liste, nb de vidéos laissées à la fin, nb d'IDs ignorés).
    """
    titles = dict(titles or {})
    by_id = {}
    for it in items:
        by_id.setdefault(it["video_id"], []).append(it)
    result, used, ignored = [], set(), 0
    for vid in ids:
        queue_ = by_id.get(vid)
        if queue_:
            it = queue_.pop(0)
            result.append(it)
            used.add(id(it))
        elif vid in titles:
            result.append(new_item(vid, titles.pop(vid), None, True, "", CHANNELS.get(vid, "")))
        else:
            ignored += 1
    rest = [it for it in items if id(it) not in used]
    return result + rest, len(rest), ignored


def orders_dir(account, playlist_id):
    return os.path.join(ACCOUNTS_DIR, account, "ordres", safe_name(playlist_id))


def save_order(account, playlist_id, playlist_title, items, name, kind):
    """Enregistre un ordre (par ID de vidéo). kind = 'manuel' ou 'auto' (les 'auto' sont limités en nombre)."""
    folder = orders_dir(account, playlist_id)
    os.makedirs(folder, exist_ok=True)
    now = datetime.now()
    data = {"name": name, "kind": kind, "date": now.strftime("%Y-%m-%d %H:%M:%S"),
            "playlist_title": playlist_title,
            "videos": [{"video_id": it["video_id"], "title": it["title"]} for it in items]}
    path = os.path.join(folder, now.strftime("%Y%m%d-%H%M%S-%f") + f"_{kind}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    autos = sorted(fn for fn in os.listdir(folder) if fn.endswith("_auto.json"))
    for fn in autos[:-ORDERS_KEEP_AUTO]:
        try:
            os.remove(os.path.join(folder, fn))
        except OSError:
            pass
    return path


def list_orders(account, playlist_id):
    """[(chemin, données)] du plus récent au plus ancien."""
    folder = orders_dir(account, playlist_id)
    out = []
    if os.path.isdir(folder):
        for fn in sorted(os.listdir(folder), reverse=True):
            if not fn.endswith(".json"):
                continue
            path = os.path.join(folder, fn)
            try:
                with open(path, encoding="utf-8") as f:
                    out.append((path, json.load(f)))
            except (OSError, ValueError):
                continue
    return out


# --- calcul du plan : le minimum d'appels API -------------------------------
def longest_increasing_subsequence(seq):
    tail_vals, tail_idx, prev = [], [], [-1] * len(seq)
    for i, x in enumerate(seq):
        k = bisect_left(tail_vals, x)
        if k == len(tail_vals):
            tail_vals.append(x)
            tail_idx.append(i)
        else:
            tail_vals[k], tail_idx[k] = x, i
        prev[i] = tail_idx[k - 1] if k > 0 else -1
    result, i = set(), (tail_idx[-1] if tail_idx else -1)
    while i != -1:
        result.add(i)
        i = prev[i]
    return result


def plan_moves(current_items, target_items):
    """Déplacements [(vidéo, position_finale)] pour passer de l'ordre actuel à l'ordre cible."""
    pos = {v["playlist_item_id"]: i for i, v in enumerate(current_items)}
    stay = longest_increasing_subsequence([pos[v["playlist_item_id"]] for v in target_items])
    current = [v["playlist_item_id"] for v in current_items]
    moves = []
    for k, item in enumerate(target_items):
        if k in stay:
            continue
        iid = item["playlist_item_id"]
        current.remove(iid)
        dest = 0 if k == 0 else current.index(target_items[k - 1]["playlist_item_id"]) + 1
        current.insert(dest, iid)
        moves.append((item, dest))
    assert current == [v["playlist_item_id"] for v in target_items]
    return moves


def build_plan(yt, playlist_id, items, removed, report=None):
    """Compare l'état réel de la playlist avec la liste de l'interface."""
    live = fetch_playlist(yt, playlist_id, report)
    live_ids = {v["playlist_item_id"] for v in live}
    kept_ids = {v["playlist_item_id"] for v in items if not v["new"]}
    removed_ids = {v["playlist_item_id"] for v in removed}

    deletes = [v for v in live if v["playlist_item_id"] in removed_ids]
    target = [v for v in items if v["new"] or v["playlist_item_id"] in live_ids]
    missing = len(items) - len(target)  # vidéos disparues de la playlist entre-temps
    extras = [v for v in live if v["playlist_item_id"] not in kept_ids
              and v["playlist_item_id"] not in removed_ids]  # ajoutées ailleurs : gardées à la fin
    target += extras

    current = [v for v in live if v["playlist_item_id"] not in removed_ids]
    moves = plan_moves(current, [v for v in target if not v["new"]])
    inserts = [(k, v) for k, v in enumerate(target) if v["new"]]
    return {"deletes": deletes, "moves": moves, "inserts": inserts,
            "missing": missing, "extras": len(extras), "live_before": live}


def execute_plan(yt, playlist_id, plan, report):
    steps = ([("del", v, None) for v in plan["deletes"]]
             + [("move", v, d) for v, d in plan["moves"]]
             + [("ins", v, k) for k, v in plan["inserts"]])
    total = len(steps)
    for n, (kind, v, pos) in enumerate(steps):
        report(tr("{0} : {1}", {'del': tr("Retrait"), 'move': tr("Déplacement"), 'ins': tr("Ajout")}[kind], v['title']), n, total)
        try:
            if kind == "del":
                try:
                    call(yt.playlistItems().delete(id=v["playlist_item_id"]))
                except HttpError as e:
                    if e.resp.status != 404:  # 404 = déjà retirée
                        raise
            elif kind == "move":
                call(yt.playlistItems().update(part="snippet", body={
                    "id": v["playlist_item_id"],
                    "snippet": {"playlistId": playlist_id, "position": pos,
                                "resourceId": {"kind": "youtube#video", "videoId": v["video_id"]}}}))
            else:
                resp = call(yt.playlistItems().insert(part="snippet", body={
                    "snippet": {"playlistId": playlist_id, "position": pos,
                                "resourceId": {"kind": "youtube#video", "videoId": v["video_id"]}}}))
                v["playlist_item_id"], v["new"] = resp["id"], False
        except QuotaError:
            raise QuotaError(n, total)
        time.sleep(0.5)
    report(tr("Terminé"), total, total)


# ----------------------------------------------------------------------------
# Interface
# ----------------------------------------------------------------------------
def matches(item, text):
    """La recherche porte sur le titre, l'ID de la vidéo et la chaîne / l'artiste."""
    return (text in item["title"].casefold() or text in item["video_id"].casefold()
            or text in (item.get("channel") or "").casefold())


def moved_items(items, original_ids):
    """Vidéos réellement déplacées : celles qu'il faudra bouger (les autres gardent leur ordre relatif)."""
    pos = {iid: i for i, iid in enumerate(original_ids)}
    cand = [it for it in items if not it["new"] and it["playlist_item_id"] in pos]
    stay = longest_increasing_subsequence([pos[it["playlist_item_id"]] for it in cand])
    return {id(it) for k, it in enumerate(cand) if k not in stay}


# (libellé, clé de tri, ordre inversé) ; les vidéos à ajouter n'ont pas de date : elles comptent comme les plus récentes
SORTS = [
    (tr("Titre A → Z"), lambda it: it["title"].casefold(), False),
    (tr("Titre Z → A"), lambda it: it["title"].casefold(), True),
    (tr("Date d'ajout : anciennes d'abord"), lambda it: it.get("added") or "9999", False),
    (tr("Date d'ajout : récentes d'abord"), lambda it: it.get("added") or "9999", True),
    (tr("Chaîne / artiste A → Z"), lambda it: (it.get("channel") or "\uffff").casefold(), False),
]

# catégories repérables : (clé, libellé, couleur)
NAV = [("dup", tr("Doublons"), "#ffe0b3"), ("gone", tr("Indisponibles"), "#f4c7c3"),
       ("new", tr("À ajouter"), "#d9f2d9"), ("moved", tr("Déplacées"), "#d6e6ff")]


# ----------------------------------------------------------------------------
# Aide intégrée (français / anglais)
# Blocs : ("h", titre) ("p", texte) ("step", texte) ("link", libellé, url) ("warn", texte)
# ----------------------------------------------------------------------------
GC = "https://console.cloud.google.com"
HELP = {
    "fr": [
        ("Démarrage", [
            ("h", "À quoi ça sert ?"),
            ("p", "Pour lire et modifier tes playlists, le programme doit demander l'autorisation à Google. "
                  "Il faut pour cela créer, une seule fois et gratuitement, un « accès API » à ton nom "
                  "(une dizaine de minutes). Chacun a le sien : le quota quotidien (10 000 unités) est lié à cet "
                  "accès, il n'est donc pas partagé avec les autres utilisateurs."),
            ("h", "Les étapes"),
            ("step", "Va sur la console Google Cloud et connecte-toi avec le compte Google qui possède les "
                     "playlists. Crée un projet (sélecteur de projet en haut de la page, puis « Nouveau projet »), "
                     "par exemple nommé « Playlist YouTube »."),
            ("link", "Ouvrir la console Google Cloud", GC + "/"),
            ("step", "Active l'API : menu « APIs et services » puis « Bibliothèque », cherche "
                     "« YouTube Data API v3 » et clique sur « Activer »."),
            ("link", "Page de YouTube Data API v3", GC + "/apis/library/youtube.googleapis.com"),
            ("step", "Configure l'écran de consentement : menu « Google Auth platform ». Si on te propose "
                     "« Commencer », clique dessus. Donne un nom à l'application (par exemple « Playlist »), choisis "
                     "ton adresse e-mail, public « Externe », ajoute ton e-mail de contact, accepte la politique "
                     "et valide."),
            ("link", "Google Auth platform", GC + "/auth/overview"),
            ("step", "Dans « Audience », ajoute ton adresse Gmail comme utilisateur test. Puis, c'est recommandé, "
                     "clique sur « Publier l'application » pour que le statut passe à « En production » : sinon "
                     "Google te déconnecte toutes les 7 jours. Inutile de la faire valider : pour un usage "
                     "personnel, tu verras seulement un écran d'avertissement (limite de 100 utilisateurs)."),
            ("link", "Audience", GC + "/auth/audience"),
            ("step", "Dans « Accès aux données » (Data Access), ajoute le niveau d'accès "
                     "« .../auth/youtube.force-ssl » de YouTube Data API v3."),
            ("link", "Accès aux données", GC + "/auth/scopes"),
            ("step", "Dans « Clients », clique sur « Créer un client », type d'application « Application de "
                     "bureau », donne un nom et valide. Télécharge le fichier JSON proposé (il s'appelle "
                     "client_secret_….json)."),
            ("link", "Clients", GC + "/auth/clients"),
            ("step", "Reviens ici : bouton « Ajouter mon compte », choisis ce fichier JSON et donne un nom au "
                     "compte. Une page de navigateur s'ouvre : connecte-toi et autorise l'accès. Si Google affiche "
                     "« Google n'a pas validé cette application », clique sur « Paramètres avancés » puis "
                     "« Accéder à … »."),
            ("warn", "Ne partage jamais ce fichier JSON, le dossier « comptes » ni le fichier config.json : "
                     "ils donnent accès à ton compte YouTube."),
        ]),
        ("Questions fréquentes", [
            ("h", "C'est quoi le « token » ?"),
            ("p", "Un fichier (token.json, dans le dossier « comptes ») que le programme crée tout seul après ta "
                  "connexion. Il lui évite de te redemander ton mot de passe. Tu n'as rien à en faire, et tu ne "
                  "dois jamais le partager."),
            ("h", "Google me demande de me reconnecter toutes les semaines"),
            ("p", "Ton application est restée en statut « Test ». Dans Google Auth platform > Audience, clique sur "
                  "« Publier l'application ». Puis menu Compte > « Oublier le compte actuel », et ajoute-le à nouveau."),
            ("h", "Erreur « Accès bloqué » ou access_denied (403)"),
            ("p", "Ton adresse n'est pas dans la liste des utilisateurs test (Audience), ou l'application n'est pas "
                  "publiée. Ajoute ton adresse ou publie l'application."),
            ("h", "Erreur « API non activée » (accessNotConfigured)"),
            ("p", "L'API YouTube Data v3 n'est pas activée dans le projet du fichier JSON que tu utilises (étape 2)."),
            ("h", "Erreur invalid_grant"),
            ("p", "L'autorisation a expiré ou a été retirée. Menu Compte > « Oublier le compte actuel », puis "
                  "ajoute-le à nouveau."),
            ("h", "« Quota atteint »"),
            ("p", "Attends la remise à zéro (minuit, heure du Pacifique, soit 9h en France) puis relance "
                  "« Appliquer » : le programme reprend là où il s'était arrêté."),
            ("h", "Puis-je utiliser plusieurs comptes ?"),
            ("p", "Oui : menu Compte > « Ajouter un compte ». Plusieurs comptes Google peuvent utiliser le même "
                  "fichier JSON (ils partagent alors le même quota)."),
        ]),
        ("Quota", [
            ("h", "Comment ça marche ?"),
            ("p", "YouTube limite le nombre d'opérations par jour : 10 000 unités par projet Google Cloud, par "
                  "défaut. Lire la liste coûte 1 unité par appel, mais chaque ajout, déplacement ou retrait de "
                  "vidéo coûte 50 unités, soit environ 200 modifications par jour. Le programme ne déplace que "
                  "le strict minimum de vidéos pour économiser le quota."),
            ("h", "Le compteur en bas de la fenêtre"),
            ("p", "C'est une estimation : l'API ne fournit pas le quota restant, le programme additionne donc les "
                  "appels qu'il fait lui-même (remise à zéro à minuit, heure du Pacifique). Il ne voit pas ce que "
                  "font d'autres outils qui utiliseraient le même projet Google Cloud. La valeur exacte se trouve "
                  "dans la page « Quotas » de la console Google Cloud."),
            ("link", "Page Quotas (valeur exacte)", GC + "/iam-admin/quotas"),
            ("p", "Si Google t'a accordé une limite plus élevée, indique-la via le menu Aide > « Modifier la "
                  "limite de quota »."),
        ]),
    ],
    "en": [
        ("Getting started", [
            ("h", "What is this for?"),
            ("p", "To read and edit your playlists, the program must ask Google for permission. For that you create, "
                  "once and for free, your own « API access » (about ten minutes). Everybody has their own: the daily "
                  "quota (10,000 units) is tied to that access, so it is not shared with other users."),
            ("h", "Steps"),
            ("step", "Open the Google Cloud console and sign in with the Google account that owns the playlists. "
                     "Create a project (project picker at the top of the page, then « New project »), for example "
                     "named « YouTube Playlist »."),
            ("link", "Open the Google Cloud console", GC + "/"),
            ("step", "Enable the API: menu « APIs & Services » then « Library », search for "
                     "« YouTube Data API v3 » and click « Enable »."),
            ("link", "YouTube Data API v3 page", GC + "/apis/library/youtube.googleapis.com"),
            ("step", "Set up the consent screen: menu « Google Auth platform ». If you are offered « Get started », "
                     "click it. Give the app a name (for example « Playlist »), choose your email address, audience "
                     "« External », add your contact email, accept the policy and confirm."),
            ("link", "Google Auth platform", GC + "/auth/overview"),
            ("step", "Under « Audience », add your Gmail address as a test user. Then, recommended, click « Publish "
                     "app » so the status becomes « In production »: otherwise Google signs you out every 7 days. "
                     "There is no need to get it verified: for personal use you will only see a warning screen "
                     "(limit of 100 users)."),
            ("link", "Audience", GC + "/auth/audience"),
            ("step", "Under « Data Access », add the scope « .../auth/youtube.force-ssl » of YouTube Data API v3."),
            ("link", "Data Access", GC + "/auth/scopes"),
            ("step", "Under « Clients », click « Create client », application type « Desktop app », give it a name "
                     "and confirm. Download the JSON file offered (it is called client_secret_….json)."),
            ("link", "Clients", GC + "/auth/clients"),
            ("step", "Come back here: click « Add my account », pick that JSON file and name the account. A browser "
                     "page opens: sign in and allow access. If Google shows « Google hasn't verified this app », "
                     "click « Advanced » then « Go to … »."),
            ("warn", "Never share that JSON file, the « comptes » folder or config.json: they give access to your "
                     "YouTube account."),
        ]),
        ("FAQ", [
            ("h", "What is the « token »?"),
            ("p", "A file (token.json, inside the « comptes » folder) that the program creates by itself after you "
                  "sign in. It avoids asking for your password again. You don't need to do anything with it, and you "
                  "must never share it."),
            ("h", "Google asks me to sign in again every week"),
            ("p", "Your app is still in « Testing » status. In Google Auth platform > Audience, click « Publish app ». "
                  "Then menu Account > « Forget the current account », and add the account again."),
            ("h", "« Access blocked » or access_denied (403) error"),
            ("p", "Your address is not in the test users list (Audience), or the app is not published. Add your "
                  "address or publish the app."),
            ("h", "« API not enabled » error (accessNotConfigured)"),
            ("p", "YouTube Data API v3 is not enabled in the project of the JSON file you use (step 2)."),
            ("h", "invalid_grant error"),
            ("p", "The authorization expired or was revoked. Menu Account > « Forget the current account », then add "
                  "the account again."),
            ("h", "« Quota reached »"),
            ("p", "Wait for the reset (midnight Pacific Time) then click « Apply to YouTube » again: the program resumes "
                  "where it stopped."),
            ("h", "Can I use several accounts?"),
            ("p", "Yes: menu Account > « Add an account ». Several Google accounts can use the same JSON file "
                  "(they then share the same quota)."),
        ]),
        ("Quota", [
            ("h", "How does it work?"),
            ("p", "YouTube limits the number of operations per day: 10,000 units per Google Cloud project by default. "
                  "Reading the list costs 1 unit per call, but every video added, moved or removed costs 50 units, "
                  "about 200 changes per day. The program only moves the strict minimum of videos to save quota."),
            ("h", "The counter at the bottom of the window"),
            ("p", "It is an estimate: the API does not provide the remaining quota, so the program adds up the calls "
                  "it makes itself (reset at midnight Pacific Time). It cannot see what other tools using the same "
                  "Google Cloud project do. The exact value is on the « Quotas » page of the Google Cloud console."),
            ("link", "Quotas page (exact value)", GC + "/iam-admin/quotas"),
            ("p", "If Google granted you a higher limit, enter it via menu Help > « Change the daily quota limit »."),
        ]),
    ],
}


class HelpWindow(tk.Toplevel):
    """Fenêtre d'aide : guide pas à pas, questions fréquentes, quota (français / anglais)."""

    def __init__(self, app, tab=0):
        super().__init__(app)
        self.app = app
        self.title("Aide / Help")
        self.geometry("820x660")
        self.minsize(560, 420)
        self.lang = tk.StringVar(value=LANG)

        top = ttk.Frame(self, padding=(10, 8))
        top.pack(fill="x")
        ttk.Radiobutton(top, text="Français", value="fr", variable=self.lang, command=self.render).pack(side="left")
        ttk.Radiobutton(top, text="English", value="en", variable=self.lang, command=self.render).pack(
            side="left", padx=(10, 0))
        ttk.Button(top, text="Ajouter mon compte… / Add my account…", command=self._add_account).pack(side="right")
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        ttk.Label(self, text=f"Version {APP_VERSION}", foreground="#666").pack(anchor="e", padx=12, pady=(0, 6))
        self.render(select=tab)

    def _add_account(self):
        self.app.add_account()

    def render(self, select=None):
        lang = self.lang.get()
        current = select if select is not None else (self.nb.index("current") if self.nb.tabs() else 0)
        for t in self.nb.tabs():
            w = self.nametowidget(t)
            self.nb.forget(t)
            w.destroy()
        for title, blocks in HELP[lang]:
            frame = ttk.Frame(self.nb)
            txt = tk.Text(frame, wrap="word", padx=14, pady=8, borderwidth=0, font=("Segoe UI", 10), cursor="arrow")
            sb = ttk.Scrollbar(frame, orient="vertical", command=txt.yview)
            txt.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y")
            txt.pack(side="left", fill="both", expand=True)
            self._fill(txt, blocks)
            txt.configure(state="disabled")
            self.nb.add(frame, text=title)
        self.nb.select(max(0, min(current, len(HELP[lang]) - 1)))

    def _fill(self, txt, blocks):
        txt.tag_configure("h", font=("Segoe UI", 12, "bold"), spacing1=12, spacing3=4)
        txt.tag_configure("p", spacing3=6)
        txt.tag_configure("step", lmargin1=6, lmargin2=30, spacing3=4)
        txt.tag_configure("warn", background="#fff4ce", lmargin1=8, lmargin2=26, spacing1=8, spacing3=8)
        n = 0
        for b in blocks:
            kind = b[0]
            if kind == "h":
                n = 0
                txt.insert("end", b[1] + "\n", "h")
            elif kind == "p":
                txt.insert("end", b[1] + "\n", "p")
            elif kind == "step":
                n += 1
                txt.insert("end", f"{n}.  {b[1]}\n", "step")
            elif kind == "warn":
                txt.insert("end", "⚠  " + b[1] + "\n", "warn")
            elif kind == "link":
                btn = ttk.Button(txt, text="🔗 " + b[1], command=lambda u=b[2]: webbrowser.open(u))
                txt.insert("end", "      ")
                txt.window_create("end", window=btn)
                txt.insert("end", "\n")


def place_block(items, block, target, after, to_start):
    """Nouvelle liste où les vidéos de block sont placées avant/après la ligne target (None = à la fin)."""
    bid = {id(b) for b in block}
    rest = [it for it in items if id(it) not in bid]
    if to_start:
        p = 0
    elif target is None:
        p = len(rest)
    elif id(items[target]) in bid:
        p = sum(1 for it in items[:target] if id(it) not in bid)
    else:
        p = next(i for i, it in enumerate(rest) if it is items[target]) + (1 if after else 0)
    return rest[:p] + block + rest[p:]


def compute_drop(items, removed, ref_items, target, after, to_start):
    """
    Dépôt de vidéos de la liste de référence dans la liste modifiée.
    Les vidéos sont identifiées par leur playlist_item_id : une vidéo déjà présente est DÉPLACÉE
    (jamais copiée, donc pas de doublon) ; une vidéo retirée est remise en place.
    target = index de la ligne visée dans items (None = sous la dernière ligne).
    Retourne (nouvelle liste, nouveaux retraits, vidéos placées) ou None s'il n'y a rien à changer.
    """
    by_id = {it["playlist_item_id"]: it for it in items}
    gone = {it["playlist_item_id"]: it for it in removed}
    block = [x for x in (by_id.get(r["playlist_item_id"]) or gone.get(r["playlist_item_id"])
                         for r in ref_items) if x is not None]
    if not block:
        return None
    bid = {id(b) for b in block}
    new = place_block(items, block, target, after, to_start)
    restored = any(id(x) in bid for x in removed)
    if [id(x) for x in new] == [id(x) for x in items] and not restored:
        return None
    return new, [x for x in removed if id(x) not in bid], block


def idle(fn):
    """Ignore l'action si un traitement est en cours."""
    def wrapper(self, *a, **k):
        if self.busy:
            return "break"
        return fn(self, *a, **k)
    return wrapper


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(tr("Organiser une playlist YouTube"))
        self.geometry("1020x700")
        self.minsize(820, 600)
        self.report_callback_exception = self._on_tk_error

        self.cfg = load_config()
        self.yt = None
        self.account = None
        self.playlist_id = None
        self.playlist_title = ""
        self.playlists = []          # [(id, titre, libellé, nombre annoncé)]
        self.expected_count = None   # nombre de vidéos annoncé par YouTube
        self.loaded_count = 0
        self.items = []              # liste affichée (ordre voulu)
        self.removed = []            # vidéos à retirer de la playlist
        self.original_ids = []       # ordre au chargement
        self.original_items = []     # vidéos dans l'ordre au chargement (liste de référence)
        self.flags = []              # catégories de chaque ligne affichée
        self.nav_vars = {}
        self.undo = []
        self.busy = False
        self.applying = False
        self.q = queue.Queue()
        self._drag_row, self._dragged, self._press_y = None, False, 0
        self._rdrag, self._rdragged, self._ry0, self._rprev = None, False, 0, ()
        self._ref_built, self._ref_cache = None, {}
        self._ghost_win = None       # cadre qui suit la souris pendant un glisser-déposer
        self.show_ref = tk.BooleanVar(value=bool(self.cfg.get("show_ref")))

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(100, self._poll)
        self.after(150, self._start)

    # ------------------------------------------------------------ construction
    def _build_ui(self):
        menubar = tk.Menu(self)
        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label=tr("Importer un ordre depuis un fichier texte…"), command=self.import_order)
        m_file.add_command(label=tr("Exporter la liste actuelle…"), command=self.export_list)
        m_file.add_separator()
        m_file.add_command(label=tr("Quitter"), command=self.on_close)
        m_ord = tk.Menu(menubar, tearoff=0)
        m_ord.add_command(label=tr("Enregistrer l'ordre actuel…    Ctrl+S"), command=self.save_order_dialog)
        m_ord.add_command(label=tr("Restaurer un ordre enregistré…"), command=self.restore_order_dialog)
        m_acc = tk.Menu(menubar, tearoff=0)
        m_acc.add_command(label=tr("Ajouter un compte…"), command=self.add_account)
        m_acc.add_command(label=tr("Oublier le compte actuel…"), command=self.remove_account)
        m_view = tk.Menu(menubar, tearoff=0)
        m_view.add_checkbutton(label=tr("Liste de référence à gauche (ordre actuel sur YouTube)"),
                               variable=self.show_ref, command=self.toggle_ref)
        menubar.add_cascade(label=tr("Fichier"), menu=m_file)
        menubar.add_cascade(label=tr("Affichage"), menu=m_view)
        menubar.add_cascade(label=tr("Ordre"), menu=m_ord)
        menubar.add_cascade(label=tr("Compte"), menu=m_acc)
        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label=tr("Guide : obtenir l'accès à l'API YouTube…"), command=lambda: self.show_help(0))
        m_help.add_command(label=tr("Questions fréquentes…"), command=lambda: self.show_help(1))
        m_help.add_command(label=tr("Quota : comment ça marche…"), command=lambda: self.show_help(2))
        m_help.add_separator()
        m_help.add_command(label=tr("Modifier la limite de quota quotidienne…"), command=self.edit_quota_limit)
        if SUPPORT_URL:
            m_help.add_command(label=tr("Soutenir le projet…"), command=lambda: webbrowser.open(SUPPORT_URL))
        menubar.add_cascade(label=tr("Aide"), menu=m_help)
        self.lang_var = tk.StringVar(value=LANG)
        m_lang = tk.Menu(menubar, tearoff=0)
        for code, name in LANGUAGES.items():
            m_lang.add_radiobutton(label=name, value=code, variable=self.lang_var, command=self.change_language)
        menubar.add_cascade(label="Langue / Language", menu=m_lang)
        self.config(menu=menubar)

        top = ttk.Frame(self, padding=(10, 10, 10, 4))
        top.pack(fill="x")
        ttk.Label(top, text=tr("Compte :")).grid(row=0, column=0, sticky="w")
        self.account_var = tk.StringVar()
        self.account_box = ttk.Combobox(top, textvariable=self.account_var, state="readonly", width=18)
        self.account_box.grid(row=0, column=1, padx=(4, 4))
        self.account_box.bind("<<ComboboxSelected>>", self.on_account_selected)
        b_add_acc = ttk.Button(top, text="+", width=3, command=self.add_account)
        b_add_acc.grid(row=0, column=2, padx=(0, 16))
        ttk.Label(top, text=tr("Playlist :")).grid(row=0, column=3, sticky="w")
        self.playlist_var = tk.StringVar()
        self.playlist_box = ttk.Combobox(top, textvariable=self.playlist_var)
        self.playlist_box.grid(row=0, column=4, sticky="ew", padx=4)
        self.playlist_box.bind("<Return>", lambda e: self.load_playlist())
        self.playlist_box.bind("<<ComboboxSelected>>", lambda e: self.load_playlist())
        b_load = ttk.Button(top, text=tr("Charger"), command=self.load_playlist)
        b_load.grid(row=0, column=5, padx=(4, 0))
        b_help = ttk.Button(top, text=tr("? Aide"), width=8, command=lambda: self.show_help(0))
        b_help.grid(row=0, column=6, padx=(10, 0))
        top.columnconfigure(4, weight=1)
        ttk.Label(top, text=tr("Choisis une de tes playlists, ou colle un lien / un ID de "
                               "playlist."),
                  foreground="#666").grid(row=1, column=3, columnspan=3, sticky="w", padx=4)

        bar = ttk.Frame(self, padding=(10, 4))
        bar.pack(fill="x")
        ttk.Label(bar, text=tr("Ajouter (ID ou lien) :")).pack(side="left")
        self.add_var = tk.StringVar()
        e_add = ttk.Entry(bar, textvariable=self.add_var, width=28)
        e_add.pack(side="left", padx=4)
        e_add.bind("<Return>", lambda e: self.add_videos())
        b_add = ttk.Button(bar, text=tr("Ajouter"), command=self.add_videos)
        b_add.pack(side="left")
        b_all = ttk.Button(bar, text=tr("Tout sélectionner"), command=self.select_matches)
        b_all.pack(side="right")
        b_next = ttk.Button(bar, text=tr("Suivant"), command=self.find_next)
        b_next.pack(side="right", padx=(0, 4))
        self.search_var = tk.StringVar()
        self.e_search = ttk.Entry(bar, textvariable=self.search_var, width=16)
        self.e_search.pack(side="right", padx=4)
        self.e_search.bind("<Return>", self.find_next)
        self.e_search.bind("<Control-Return>", self.select_matches)
        ttk.Label(bar, text=tr("Rechercher :")).pack(side="right", padx=(12, 0))

        mid = ttk.Frame(self, padding=(10, 4))
        mid.pack(fill="both", expand=True)
        self.paned = ttk.PanedWindow(mid, orient="horizontal")
        self.paned.pack(side="left", fill="both", expand=True)

        def make_tree(parent, title, cols):
            ttk.Label(parent, text=title, foreground="#666").pack(anchor="w", pady=(0, 4))
            box = ttk.Frame(parent)
            box.pack(fill="both", expand=True)
            tree = ttk.Treeview(box, columns=cols, show="headings", selectmode="extended")
            sb = ttk.Scrollbar(box, orient="vertical")
            # commandes Tcl directes (sans passer par Python) : défilement plus fluide
            tree.configure(yscrollcommand=f"{sb} set")
            sb.configure(command=f"{tree} yview")
            tree.pack(side="left", fill="both", expand=True)
            sb.pack(side="left", fill="y")
            return tree

        # liste de référence (gauche, lecture seule) : ajoutée au volet seulement quand on l'affiche
        self.ref_frame = ttk.Frame(self.paned)
        self.ref_tree = make_tree(self.ref_frame, tr("Référence : ordre actuel sur YouTube (lecture seule)"),
                                  ("n", "etat", "titre"))
        for col, text, w, anchor, stretch in (("n", tr("N°"), 55, "e", False), ("etat", tr("Nouvelle place"), 100, "w", False),
                                              ("titre", tr("Titre"), 300, "w", True)):
            self.ref_tree.heading(col, text=text)
            self.ref_tree.column(col, width=w, anchor=anchor, stretch=stretch)
        self.ref_tree.tag_configure("gone", foreground="#999999")

        self.right_frame = ttk.Frame(self.paned)
        self.paned.add(self.right_frame, weight=1)
        self.tree = make_tree(self.right_frame, tr("Liste modifiée : c'est elle qui sera appliquée"),
                              ("n", "etat", "titre", "id"))
        self.tree.heading("n", text=tr("N°"))
        self.tree.heading("etat", text=tr("État"))
        self.tree.heading("titre", text=tr("Titre"))
        self.tree.heading("id", text="ID")
        self.tree.column("n", width=55, anchor="e", stretch=False)
        self.tree.column("etat", width=120, stretch=False)
        self.tree.column("titre", width=500)
        self.tree.column("id", width=120, stretch=False)
        self.tree.tag_configure("new", background="#d9f2d9", foreground="#000000")
        self.tree.tag_configure("dup", background="#ffe0b3", foreground="#000000")
        self.tree.tag_configure("gone", background="#f4c7c3", foreground="#000000")
        self.tree.tag_configure("moved", background="#d6e6ff", foreground="#000000")
        self.drop_bar = tk.Frame(self.tree, height=3, bg="#1a73e8")  # barre « la vidéo ira ici »

        side = ttk.Frame(mid, padding=(10, 0, 0, 0))
        side.pack(side="right", fill="y", before=self.paned)
        self.side_buttons = []

        def group(title, specs):
            box = ttk.LabelFrame(side, text=title, padding=(8, 2, 8, 6))
            box.pack(fill="x", pady=(0, 8))
            for text, cmd in specs:
                b = ttk.Button(box, text=text, command=cmd, width=26)
                b.pack(pady=1, fill="x")
                self.side_buttons.append(b)

        view = ttk.LabelFrame(side, text=tr("Affichage"), padding=(8, 2, 8, 6))
        view.pack(fill="x", pady=(0, 8))
        ttk.Checkbutton(view, text=tr("Liste de référence à gauche"), variable=self.show_ref,
                        command=self.toggle_ref).pack(anchor="w")
        group(tr("Déplacer la sélection"), [
            (tr("▲ Monter   (Ctrl+↑)"), lambda: self.step(-1)),
            (tr("▼ Descendre   (Ctrl+↓)"), lambda: self.step(1)),
            (tr("⤒ Au début   (Ctrl+Début)"), lambda: self.move_block(0)),
            (tr("⤓ À la fin   (Ctrl+Fin)"), lambda: self.move_block(10 ** 9)),
            ("Position…   (Ctrl+G)", self.ask_position)])

        lst = ttk.LabelFrame(side, text=tr("Liste"), padding=(8, 2, 8, 6))
        lst.pack(fill="x", pady=(0, 8))
        mb = ttk.Menubutton(lst, text=tr("Trier toute la liste par…  ▾"), width=26)
        menu = tk.Menu(mb, tearoff=0)
        for label, key, rev in SORTS:
            menu.add_command(label=label, command=lambda l=label, k=key, r=rev: self.sort_by(l, k, r))
        mb["menu"] = menu
        mb.pack(pady=1, fill="x")
        b_undo = ttk.Button(lst, text=tr("↶ Annuler   (Ctrl+Z)"), command=self.undo_last, width=26)
        b_undo.pack(pady=1, fill="x")
        self.side_buttons += [mb, b_undo]

        nav = ttk.LabelFrame(side, text=tr("Repérer"), padding=(6, 2, 6, 6))
        nav.pack(fill="x", pady=(0, 8))
        for cat, name, color in NAV:
            row = ttk.Frame(nav)
            row.pack(fill="x", pady=1)
            ttk.Button(row, text="◀", width=3, command=lambda c=cat: self.jump(c, -1)).pack(side="left")
            self.nav_vars[cat] = tk.StringVar(value=f"{name} (0)")
            tk.Label(row, textvariable=self.nav_vars[cat], bg=color, fg="#000000", anchor="w",
                     padx=6).pack(side="left", fill="x", expand=True, padx=2)
            ttk.Button(row, text="▶", width=3, command=lambda c=cat: self.jump(c, 1)).pack(side="left")

        ttk.Frame(side).pack(expand=True, fill="y")  # espace : isole « Retirer » en bas
        group(tr("Attention"), [(tr("✖ Retirer   (Suppr)"), self.remove_selected)])

        bottom = ttk.Frame(self, padding=(10, 4, 10, 10))
        bottom.pack(fill="x")
        self.status_var = tk.StringVar()
        ttk.Label(bottom, textvariable=self.status_var).pack(side="left")
        style = ttk.Style()
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        self.b_apply = ttk.Button(bottom, text=tr("Appliquer sur YouTube"), style="Accent.TButton", command=self.apply)
        self.b_apply.pack(side="right")
        self.progress = ttk.Progressbar(bottom, length=200)
        self.progress.pack(side="right", padx=10)
        self.quota_var = tk.StringVar()
        self.quota_label = ttk.Label(bottom, textvariable=self.quota_var, cursor="hand2")
        self.quota_label.pack(side="right", padx=(0, 6))
        self.quota_label.bind("<Button-1>", lambda e: self.show_help(2))
        self.update_quota_label()

        self.buttons = [b_add_acc, b_load, b_add, b_next, b_all, self.b_apply] + self.side_buttons

        self.tree.bind("<ButtonPress-1>", self._on_press)
        self.tree.bind("<B1-Motion>", self._on_motion)
        self.tree.bind("<ButtonRelease-1>", self._on_release)
        self.tree.bind("<Delete>", self.remove_selected)
        for seq, fn in (("<Control-Up>", lambda: self.step(-1)), ("<Control-Down>", lambda: self.step(1)),
                        ("<Control-Home>", lambda: self.move_block(0)),
                        ("<Control-End>", lambda: self.move_block(10 ** 9)),
                        ("<Control-g>", self.ask_position), ("<Control-s>", self.save_order_dialog),
                        ("<Control-z>", self.undo_last)):
            handler = self._shortcut(fn)
            self.tree.bind(seq, handler)  # sur la liste : bloque aussi le comportement par défaut
            self.bind(seq, handler)       # ailleurs dans la fenêtre
        self.bind("<Control-f>", lambda e: (self.e_search.focus_set(), "break")[1])

        self.ref_tree.bind("<ButtonPress-1>", self._ref_press)
        self.ref_tree.bind("<B1-Motion>", self._ref_motion)
        self.ref_tree.bind("<ButtonRelease-1>", self._ref_release)
        self.ref_tree.bind("<Double-1>", self._ref_locate)
        self.tree.bind("<Double-1>", self._open_row)
        self.tree.bind("<Button-3>", lambda e: self._popup(e, "right"))
        self.ref_tree.bind("<Button-3>", lambda e: self._popup(e, "left"))
        if self.show_ref.get():
            self.paned.insert(0, self.ref_frame, weight=1)
            self.geometry(f"{min(1280, self.winfo_screenwidth() - 40)}x700")

    # ------------------------------------------------------------ tâches en arrière-plan
    def set_busy(self, busy, text=None):
        self.busy = busy
        for b in self.buttons:
            b.configure(state="disabled" if busy else "normal")
        self.account_box.configure(state="disabled" if busy else "readonly")
        self.playlist_box.configure(state="disabled" if busy else "normal")
        if busy:
            self.progress.configure(mode="indeterminate", value=0)
            self.progress.start(15)
            if text:
                self.status_var.set(text)
        else:
            self.progress.stop()
            self.progress.configure(mode="determinate", value=0)

    def run_job(self, fn, on_done, text=tr("Veuillez patienter…")):
        if self.busy:
            return
        self.set_busy(True, text)

        def target():
            try:
                res = fn(self.report)
            except Exception as e:
                self.q.put(("error", e, traceback.format_exc()))
                return
            self.q.put(("done", on_done, res))
        threading.Thread(target=target, daemon=True).start()

    def report(self, text, done=None, total=None):
        self.q.put(("progress", text, done, total))

    def _poll(self):
        try:
            while True:
                msg = self.q.get_nowait()
                try:
                    if msg[0] == "progress":
                        self.status_var.set(msg[1])
                        if msg[3]:
                            self.progress.stop()
                            self.progress.configure(mode="determinate", maximum=msg[3], value=msg[2] or 0)
                    elif msg[0] == "done":
                        self.set_busy(False)
                        msg[1](msg[2])
                    else:
                        self.set_busy(False)
                        self._show_error(msg[1], msg[2])
                except Exception as e:
                    self.set_busy(False)
                    self._show_error(e, traceback.format_exc())
        except queue.Empty:
            pass
        self._poll_n = getattr(self, "_poll_n", 0) + 1
        if QUOTA.version != getattr(self, "_quota_seen", -1) or self._poll_n % 300 == 0:
            self._quota_seen = QUOTA.version
            self.update_quota_label()
        self.after(100, self._poll)

    # ------------------------------------------------------------ erreurs
    def _on_tk_error(self, exc, val, tb):
        self._show_error(val, "".join(traceback.format_exception(exc, val, tb)))

    def _show_error(self, exc, tb=""):
        drafted = False
        if self.applying:
            self.applying = False
            self.save_draft()
            drafted = True
        again = (tr("\n\nTes modifications sont conservées : relance « Appliquer sur "
                    "YouTube » (même après avoir fermé le programme, elles seront "
                    "proposées au rechargement de la playlist).")
                 if drafted else "")
        if isinstance(exc, QuotaError):
            self.refresh()
            if exc.total:
                messagebox.showwarning(
                    tr("Quota YouTube atteint"),
                    tr("Le quota quotidien de l'API est atteint après {0}/{1} "
                       "opérations.\nIl est remis à zéro vers 9h (heure de France).{2}", exc.done, exc.total, again))
            else:
                messagebox.showwarning(tr("Quota YouTube atteint"),
                                       tr("Le quota quotidien de l'API est atteint. Réessaie vers 9h "
                                          "(heure de France)."))
            return
        if isinstance(exc, HttpError) and exc.resp.status == 404:
            msg = tr("Playlist ou vidéo introuvable. Vérifie l'ID et que la playlist "
                     "appartient bien à ce compte.")
        elif isinstance(exc, NET_ERRORS):
            msg = (tr("La connexion à YouTube a été coupée (erreur réseau, après "
                      "plusieurs essais).\n\nCauses fréquentes : un antivirus ou "
                      "pare-feu qui analyse les connexions sécurisées, un VPN / proxy, "
                      "ou une connexion Wi-Fi instable.\nRéessaie ; si ça persiste, "
                      "désactive temporairement le VPN ou l'analyse HTTPS de "
                      "l'antivirus."))
        else:
            msg = str(exc)[:600] or exc.__class__.__name__
        try:
            with open(os.path.join(BASE_DIR, "erreur.log"), "a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "\n" + tb + "\n")
        except OSError:
            pass
        self.refresh()
        messagebox.showerror(tr("Erreur"), msg + again)

    # ------------------------------------------------------------ comptes
    def _start(self):
        names = list(self.cfg["accounts"])
        self.account_box["values"] = names
        self.refresh()
        if not names:
            self.show_help(0)  # premier lancement : guide pas à pas
            return
        last = self.cfg.get("last_account")
        self.connect(last if last in names else names[0])

    def connect(self, name):
        self.account = name
        self.cfg["last_account"] = name
        save_config(self.cfg)
        self.account_var.set(name)
        self.yt, self.playlists, self.playlist_id = None, [], None
        self.items, self.removed, self.original_ids, self.undo = [], [], [], []
        self.original_items = []
        self.playlist_var.set("")
        self.playlist_box["values"] = []
        self.refresh()
        folder = os.path.join(ACCOUNTS_DIR, name)
        QUOTA.set_project(project_key(folder), self.cfg.get("quota_limit"))

        def job(report):
            report(tr("Connexion à YouTube… (une page de navigateur peut s'ouvrir)"))
            yt = get_service(folder)
            report(tr("Récupération de tes playlists…"))
            return yt, list_my_playlists(yt)
        self.run_job(job, self._connected, tr("Connexion à YouTube…"))

    def _connected(self, res):
        self.yt, self.playlists = res
        self.playlist_box["values"] = [lab for _, _, lab, _ in self.playlists]
        last = self.cfg["accounts"].get(self.account, {}).get("last_playlist")
        if last:
            label = next((lab for i, _, lab, _ in self.playlists if i == last), last)
            self.playlist_var.set(label)
            self.load_playlist(pid=last)
        else:
            self.status_var.set(tr("Connecté. Choisis une playlist puis clique sur « Charger »."))

    @idle
    def on_account_selected(self, _=None):
        name = self.account_var.get()
        if name == self.account:
            return
        if self.is_dirty() and not messagebox.askyesno(
                tr("Modifications non appliquées"), tr("Changer de compte et perdre les modifications en cours ?")):
            self.account_var.set(self.account)
            return
        self.connect(name)

    @idle
    def add_account(self):
        if not messagebox.askyesno(
                tr("Ajouter un compte"),
                tr("As-tu déjà le fichier JSON de l'accès API (« credentials.json » "
                   "ou « client_secret_….json ») ?\n\nOui : tu le choisis maintenant, "
                   "puis une page de navigateur s'ouvre pour te connecter à "
                   "YouTube.\nNon : j'ouvre le guide pas à pas pour l'obtenir.")):
            self.show_help(0)
            return
        path = filedialog.askopenfilename(title=tr("Choisir credentials.json"), initialdir=BASE_DIR,
                                          filetypes=[(tr("Fichier JSON"), "*.json"), (tr("Tous"), "*.*")])
        if not path:
            return
        name = simpledialog.askstring(tr("Nom du compte"), tr("Donne un nom à ce compte (ex : Perso) :"),
                                      initialvalue=tr("Compte {0}", len(self.cfg['accounts']) + 1), parent=self)
        name = safe_name(name or "")
        if not name:
            return
        if name in self.cfg["accounts"]:
            messagebox.showwarning(tr("Nom déjà utilisé"), tr("Un compte porte déjà ce nom."))
            return
        folder = os.path.join(ACCOUNTS_DIR, name)
        os.makedirs(folder, exist_ok=True)
        shutil.copyfile(path, os.path.join(folder, "credentials.json"))
        self.cfg["accounts"][name] = {}
        save_config(self.cfg)
        self.account_box["values"] = list(self.cfg["accounts"])
        self.connect(name)

    @idle
    def remove_account(self):
        if not self.account:
            return
        if not messagebox.askyesno(
                tr("Oublier ce compte"),
                tr("Oublier le compte « {0} » ?\nSes fichiers de connexion locaux "
                   "seront supprimés (tes playlists YouTube ne sont pas touchées).", self.account)):
            return
        shutil.rmtree(os.path.join(ACCOUNTS_DIR, self.account), ignore_errors=True)
        self.cfg["accounts"].pop(self.account, None)
        names = list(self.cfg["accounts"])
        self.cfg["last_account"] = names[0] if names else None
        save_config(self.cfg)
        self.account_box["values"] = names
        self.account, self.yt, self.playlist_id = None, None, None
        self.items, self.removed, self.original_ids, self.undo = [], [], [], []
        self.original_items = []
        self.account_var.set("")
        self.playlist_var.set("")
        if names:
            self.connect(names[0])
        else:
            self.refresh()

    # ------------------------------------------------------------ chargement
    @idle
    def load_playlist(self, pid=None):
        if not self.yt:
            messagebox.showinfo(tr("Pas de connexion"), tr("Ajoute ou sélectionne d'abord un compte."))
            return
        text = self.playlist_var.get().strip()
        if pid is None:
            pid = (next((i for i, _, lab, _ in self.playlists if lab.casefold() == text.casefold()), None)
                   or next((i for i, t, _, _ in self.playlists if t.casefold() == text.casefold()), None)
                   or parse_playlist_id(text))
            if not pid:
                messagebox.showwarning("Playlist", tr("Choisis une playlist dans la liste ou colle son lien / son ID."))
                return
            if self.is_dirty() and not messagebox.askyesno(
                    tr("Modifications non appliquées"), tr("Charger cette playlist et perdre les modifications en cours ?")):
                return
        title = next((t for i, t, _, _ in self.playlists if i == pid), text or pid)

        def job(report):
            info = {}
            items = fetch_playlist(self.yt, pid, report, info)
            return items, fetch_item_count(self.yt, pid) or info.get("total")
        self.run_job(job, lambda res: self._loaded(pid, title, res[0], res[1]), tr("Chargement de la playlist…"))

    def _loaded(self, pid, title, items, expected=None):
        self.playlist_id, self.playlist_title = pid, title
        self.expected_count, self.loaded_count = expected, len(items)
        self.items, self.removed, self.undo = items, [], []
        self.original_ids = [it["playlist_item_id"] for it in items]
        self.original_items = list(items)
        self.cfg["accounts"].setdefault(self.account, {})["last_playlist"] = pid
        save_config(self.cfg)
        self.refresh()
        if expected and expected > len(items):
            messagebox.showwarning(
                tr("Vidéos non renvoyées par YouTube"),
                tr("YouTube annonce {0} vidéos dans cette playlist, mais n'en a "
                   "renvoyé que {1}.\n\nLes vidéos supprimées, privées ou bloquées ne "
                   "sont pas toujours renvoyées : elles restent dans la playlist "
                   "mais n'apparaissent pas ici.\nLes positions appliquées peuvent "
                   "alors être légèrement décalées.", expected, len(items)))
        self.try_restore_draft()

    # ------------------------------------------------------------ brouillon (reprise après erreur)
    def draft_path(self):
        return os.path.join(ACCOUNTS_DIR, self.account, "brouillon.json")

    def save_draft(self):
        try:
            with open(self.draft_path(), "w", encoding="utf-8") as f:
                json.dump({"playlist_id": self.playlist_id, "items": self.items, "removed": self.removed},
                          f, ensure_ascii=False)
        except (OSError, TypeError):
            pass

    def try_restore_draft(self):
        path = self.draft_path()
        if not os.path.exists(path):
            return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return
        if data.get("playlist_id") != self.playlist_id:
            return
        if messagebox.askyesno(tr("Modifications en attente"),
                               tr("Une précédente application n'a pas pu aller jusqu'au "
                                  "bout.\nReprendre ces modifications là où elles en étaient ?")):
            self.items, self.removed = data["items"], data["removed"]
            self.refresh()
        else:
            os.remove(path)

    # ------------------------------------------------------------ affichage
    def is_dirty(self):
        return (bool(self.removed) or any(it["new"] for it in self.items)
                or [it["playlist_item_id"] for it in self.items if not it["new"]] != self.original_ids)

    def refresh(self, select=None):
        chosen = {id(x) for x in (select or [])}
        self.tree.delete(*self.tree.get_children())
        sel = []
        counts = Counter(it["video_id"] for it in self.items)
        dups = sum(1 for c in counts.values() if c > 1)
        moved = moved_items(self.items, self.original_ids)
        self.flags = []  # catégories de chaque ligne (pour les boutons ◀ ▶)
        for i, it in enumerate(self.items):
            notes, tag, fl = [], (), set()
            if id(it) in moved:
                notes.append(tr("Déplacée"))
                tag = ("moved",)
                fl.add("moved")
            if it["new"]:
                notes.append(tr("À ajouter"))
                tag = ("new",)
                fl.add("new")
            if counts[it["video_id"]] > 1:
                notes.append(tr("Doublon"))
                tag = ("dup",)
                fl.add("dup")
            if it["title"].strip().casefold() in UNAVAILABLE_TITLES:
                notes.append(tr("Indisponible"))
                tag = ("gone",)
                fl.add("gone")
            self.flags.append(fl)
            self.tree.insert("", "end", iid=str(i), tags=tag,
                             values=(i + 1, " · ".join(notes), it["title"], it["video_id"]))
            if id(it) in chosen:
                sel.append(str(i))
        if sel:
            self.tree.selection_set(sel)
            self.tree.see(sel[0])
        dirty = self.is_dirty()
        n_gone = sum(1 for fl in self.flags if "gone" in fl)
        tot = Counter(c for fl in self.flags for c in fl)
        for cat, name, _ in NAV:
            self.nav_vars[cat].set(f"{name} ({tot[cat]})")
        if not self.account:
            self.status_var.set(tr("Aucun compte : menu Compte ▸ Ajouter un compte…"))
        elif not self.playlist_id:
            self.status_var.set(tr("Choisis une playlist puis clique sur « Charger »."))
        else:
            news = sum(1 for it in self.items if it["new"])
            parts = [tr("{0} vidéos", len(self.items))]
            if self.expected_count and self.expected_count > self.loaded_count:
                parts.append(tr("YouTube en annonce {0}", self.expected_count))
            if dups:
                parts.append(tr("⚠ {0} doublon(s)", dups))
            if n_gone:
                parts.append(tr("⚠ {0} indisponible(s)", n_gone))
            if news:
                parts.append(tr("{0} à ajouter", news))
            if moved:
                parts.append(tr("{0} déplacée(s)", len(moved)))
            if self.removed:
                parts.append(tr("{0} à retirer", len(self.removed)))
            if dirty:
                parts.append(tr("modifications non appliquées"))
            self.status_var.set(" · ".join(parts))
        title = tr("Organiser une playlist YouTube")
        if self.account:
            title += f" - {self.account}"
        if self.playlist_id:
            title += f" - {self.playlist_title}"
        self.title(("* " if dirty else "") + title)
        self.refresh_ref()

    def selected_indices(self):
        return sorted(int(i) for i in self.tree.selection())

    # ------------------------------------------------------------ édition
    def push_undo(self):
        self.undo.append((list(self.items), list(self.removed)))
        del self.undo[:-50]

    def _set_items(self, items, select):
        self.push_undo()
        self.items = items
        self.refresh(select)

    @idle
    def undo_last(self, _=None):
        if self.undo:
            self.items, self.removed = self.undo.pop()
            self.refresh()
        return "break"

    @idle
    def move_block(self, dest):
        """Place la sélection à partir de la position dest (0 = début)."""
        sel = self.selected_indices()
        if not sel:
            return
        s = set(sel)
        block = [self.items[i] for i in sel]
        rest = [it for i, it in enumerate(self.items) if i not in s]
        d = max(0, min(dest, len(rest)))
        self._set_items(rest[:d] + block + rest[d:], block)

    @idle
    def ask_position(self):
        if not self.selected_indices():
            return
        n = simpledialog.askinteger("Position", tr("Nouvelle position (1 à {0}) :", len(self.items)),
                                    minvalue=1, maxvalue=len(self.items), parent=self)
        if n:
            self.move_block(n - 1)

    @idle
    def step(self, delta):
        sel = self.selected_indices()
        if not sel:
            return
        items = list(self.items)
        chosen = {id(items[i]) for i in sel}
        for i in (sel if delta < 0 else reversed(sel)):
            j = i + delta
            if 0 <= j < len(items) and id(items[j]) not in chosen:
                items[i], items[j] = items[j], items[i]
        if [id(x) for x in items] != [id(x) for x in self.items]:
            self._set_items(items, [x for x in items if id(x) in chosen])

    @idle
    def sort_by(self, label, key, reverse=False):
        if not self.items:
            return
        try:  # on garde l'ordre actuel avant de le remplacer
            save_order(self.account, self.playlist_id, self.playlist_title, self.items,
                       tr("Avant tri : {0}", label), "auto")
        except OSError:
            pass
        self._set_items(sorted(self.items, key=key, reverse=reverse), self.selected_items())

    def selected_items(self):
        return [self.items[i] for i in self.selected_indices()]

    @idle
    def remove_selected(self, _=None):
        sel = self.selected_indices()
        if not sel:
            return "break"
        self.push_undo()
        s = set(sel)
        for i in sel:
            it = self.items[i]
            if not it["new"] and it["playlist_item_id"]:
                self.removed.append(it)
        self.items = [it for i, it in enumerate(self.items) if i not in s]
        self.refresh()
        return "break"

    @idle
    def find_next(self, _=None):
        text = self.search_var.get().strip().casefold()
        if not text or not self.items:
            return
        sel = self.selected_indices()
        start = sel[-1] + 1 if sel else 0
        n = len(self.items)
        for k in range(n):
            i = (start + k) % n
            if matches(self.items[i], text):
                self.tree.selection_set(str(i))
                self.tree.see(str(i))
                self.tree.focus(str(i))
                return
        self.status_var.set(tr("Aucun résultat pour « {0} »", self.search_var.get().strip()))

    # ------------------------------------------------------------ glisser-déposer
    def _on_press(self, e):
        if self.busy:
            return "break"
        row = self.tree.identify_row(e.y)
        self._drag_row = row or None
        self._dragged = False
        self._press_y = e.y
        if row and row in self.tree.selection() and not (e.state & 0x0005):  # ni Maj ni Ctrl
            self.tree.focus_set()
            return "break"  # garde la multi-sélection pour la déplacer

    def _on_motion(self, e):
        if not self._drag_row or self.busy:
            return
        if abs(e.y - self._press_y) > 4:
            self._dragged = True
            self.tree.configure(cursor="hand2")
        if self._dragged:
            self._ghost(e, [self.items[i] for i in self.selected_indices()])
            if 0 <= e.x < self.tree.winfo_width() and 0 <= e.y < self.tree.winfo_height():
                self._show_drop_bar(e.x, e.y)
            else:
                self._hide_drop_bar()
        h = self.tree.winfo_height()
        if e.y < 28:
            self.tree.yview_scroll(-1, "units")
        elif e.y > h - 20:
            self.tree.yview_scroll(1, "units")

    def _on_release(self, e):
        self.tree.configure(cursor="")
        self._ghost_hide()
        self._hide_drop_bar()
        if not self._drag_row or self.busy:
            return
        row = self.tree.identify_row(e.y)
        region = self.tree.identify_region(e.x, e.y)
        if not self._dragged:
            if self._drag_row in self.tree.selection() and len(self.tree.selection()) > 1 and not (e.state & 0x0005):
                self.tree.selection_set(self._drag_row)
        else:
            sel = self.selected_indices()
            inside = 0 <= e.x < self.tree.winfo_width() and 0 <= e.y < self.tree.winfo_height()
            if sel and inside:  # lâché hors de la liste : on annule
                block = [self.items[i] for i in sel]
                target, after, to_start, _ = self._drop_spot(e.x, e.y)
                new = place_block(self.items, block, target, after, to_start)
                if [id(x) for x in new] != [id(x) for x in self.items]:
                    self._set_items(new, block)
        self._drag_row, self._dragged = None, False

    # ------------------------------------------------------------ repérage, sélection, ouverture
    @idle
    def jump(self, cat, direction):
        """Passe à la vidéo précédente / suivante d'une catégorie (doublons, indisponibles…)."""
        idx = [i for i, fl in enumerate(self.flags) if cat in fl]
        name = next(n for c, n, _ in NAV if c == cat)
        if not idx:
            self.status_var.set(tr("Aucune vidéo dans « {0} ».", name))
            return
        sel = self.selected_indices()
        if direction > 0:
            cur = sel[-1] if sel else -1
            nxt = next((i for i in idx if i > cur), idx[0])
        else:
            cur = sel[0] if sel else len(self.items)
            nxt = next((i for i in reversed(idx) if i < cur), idx[-1])
        self.tree.selection_set(str(nxt))
        self.tree.see(str(nxt))
        self.tree.focus(str(nxt))
        self.status_var.set(tr("{0} : {1} sur {2}", name, idx.index(nxt) + 1, len(idx)))

    @idle
    def select_matches(self, _=None):
        """Sélectionne toutes les vidéos qui correspondent à la recherche, pour les déplacer ensemble."""
        text = self.search_var.get().strip().casefold()
        if not text or not self.items:
            return
        hits = [str(i) for i, it in enumerate(self.items)
                if matches(it, text)]
        if not hits:
            self.status_var.set(tr("Aucun résultat pour « {0} »", self.search_var.get().strip()))
            return
        self.tree.selection_set(hits)
        self.tree.see(hits[0])
        self.status_var.set(tr("{0} vidéo(s) sélectionnée(s) : déplace-les ensemble "
                               "(glisser-déposer, Ctrl+↑/↓, « À la fin »…).", len(hits)))

    def open_video(self, video_id):
        webbrowser.open(f"https://www.youtube.com/watch?v={video_id}")

    def _open_row(self, e):
        row = self.tree.identify_row(e.y)
        if row and not self.busy:
            self.open_video(self.items[int(row)]["video_id"])

    def _popup(self, e, which):
        """Menu du clic droit sur une ligne."""
        tree = self.tree if which == "right" else self.ref_tree
        row = tree.identify_row(e.y)
        if not row or self.busy:
            return
        if row not in tree.selection():
            tree.selection_set(row)
        it = (self.items if which == "right" else self.original_items)[int(row)]
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label=tr("Ouvrir la vidéo sur YouTube"), command=lambda: self.open_video(it["video_id"]))
        if which == "right":
            menu.add_command(label=tr("Retirer de la playlist"), command=self.remove_selected)
        try:
            menu.tk_popup(e.x_root, e.y_root)
        finally:
            menu.grab_release()

    # ------------------------------------------------------------ cadre qui suit la souris
    def _ghost(self, e, items):
        """Cadre opaque avec le titre de la (ou des) vidéo(s) déplacée(s), comme dans l'explorateur."""
        if not items:
            return
        if self._ghost_win is None:
            title = items[0]["title"]
            title = title if len(title) <= 55 else title[:54] + "…"
            n = len(items) - 1
            text = title if n == 0 else tr("{0}\n+ {1} autre{2} vidéo{3}", title, n, 's' if n > 1 else '', 's' if n > 1 else '')
            win = tk.Toplevel(self)
            win.overrideredirect(True)
            try:
                win.attributes("-topmost", True)
            except tk.TclError:
                pass
            try:
                win.attributes("-disabled", True)  # Windows : ne vole ni le focus ni les clics
            except tk.TclError:
                pass
            tk.Label(win, text=text, justify="left", anchor="w", bg="#ffffff", fg="#000000",
                     relief="solid", borderwidth=1, padx=8, pady=3).pack()
            self._ghost_win = win
        self._ghost_win.geometry(f"+{e.x_root - 12}+{e.y_root - 10}")  # le curseur est dans le cadre : on « tient » la vidéo

    def _ghost_hide(self):
        if self._ghost_win is not None:
            self._ghost_win.destroy()
            self._ghost_win = None

    # ------------------------------------------------------------ barre d'insertion
    def _drop_spot(self, rx, ry):
        """Où irait une vidéo lâchée en (rx, ry) dans la liste de droite :
        (index de la ligne visée ou None = fin, après ?, début ?, hauteur y de la barre)."""
        if self.tree.identify_region(rx, ry) == "heading":  # sur l'en-tête : avant la première ligne visible
            for y in range(max(ry, 0), max(ry, 0) + 80, 4):
                r = self.tree.identify_row(y)
                if r:
                    box = self.tree.bbox(r)
                    return int(r), False, False, box[1] if box else 0
            return None, False, False, 0
        row = self.tree.identify_row(ry)
        if row:
            box = self.tree.bbox(row)
            after = bool(box) and ry > box[1] + box[3] / 2  # moitié basse de la ligne : on place après
            return int(row), after, False, (box[1] + (box[3] if after else 0)) if box else 0
        kids = self.tree.get_children()
        box = self.tree.bbox(kids[-1]) if kids else None
        return None, False, False, (box[1] + box[3]) if box else 0  # sous la dernière ligne : fin de liste

    def _show_drop_bar(self, rx, ry):
        y = self._drop_spot(rx, ry)[3]
        self.drop_bar.place(x=0, y=max(0, y - 1), relwidth=1.0, height=3)
        self.drop_bar.lift()

    def _hide_drop_bar(self):
        self.drop_bar.place_forget()

    # ------------------------------------------------------------ liste de référence (gauche)
    def toggle_ref(self):
        self.cfg["show_ref"] = bool(self.show_ref.get())
        save_config(self.cfg)
        if self.show_ref.get():
            self.paned.insert(0, self.ref_frame, weight=1)
            if self.winfo_width() < 1200:
                self.geometry(f"{min(1280, self.winfo_screenwidth() - 40)}x{self.winfo_height()}")
            self._ref_built = None
            self.refresh_ref()
        else:
            self.paned.forget(self.ref_frame)

    def refresh_ref(self):
        """Met à jour la liste de gauche : ordre d'origine + nouvelle place de chaque vidéo."""
        if not self.show_ref.get():
            return
        rt = self.ref_tree
        if self._ref_built is not self.original_items:  # nouvelle playlist chargée : tout reconstruire
            rt.delete(*rt.get_children())
            for i, it in enumerate(self.original_items):
                rt.insert("", "end", iid=str(i), values=(i + 1, "", it["title"]))
            self._ref_built, self._ref_cache = self.original_items, {}
        now = {it["playlist_item_id"]: i + 1 for i, it in enumerate(self.items) if it["playlist_item_id"]}
        for i, it in enumerate(self.original_items):
            pos = now.get(it["playlist_item_id"])
            if pos is None:
                state = (tr("retirée"), ("gone",))
            else:
                state = ("" if pos == i + 1 else f"→ {pos}", ())
            if self._ref_cache.get(i) != state:  # on ne touche que les lignes qui changent
                rt.item(str(i), values=(i + 1, state[0], it["title"]), tags=state[1])
                self._ref_cache[i] = state

    def _inside_right(self, e):
        rx = e.x_root - self.tree.winfo_rootx()
        ry = e.y_root - self.tree.winfo_rooty()
        return 0 <= rx < self.tree.winfo_width() and 0 <= ry < self.tree.winfo_height(), rx, ry

    def _restore_right_selection(self):
        if self._rprev:
            self.tree.selection_set(self._rprev)
        else:
            self.tree.selection_remove(self.tree.selection())

    def _ref_press(self, e):
        if self.busy:
            return "break"
        row = self.ref_tree.identify_row(e.y)
        self._rdrag, self._rdragged, self._ry0 = row or None, False, e.y
        self._rprev = self.tree.selection()
        if row and row in self.ref_tree.selection() and not (e.state & 0x0005):  # ni Maj ni Ctrl
            self.ref_tree.focus_set()
            return "break"  # garde la multi-sélection pour la glisser

    def _ref_motion(self, e):
        if not self._rdrag or self.busy:
            return
        if abs(e.y - self._ry0) > 4:
            self._rdragged = True
            self.ref_tree.configure(cursor="hand2")
        if not self._rdragged:
            return
        self._ghost(e, [self.original_items[int(i)] for i in sorted(self.ref_tree.selection(), key=int)])
        inside, rx, ry = self._inside_right(e)
        if inside:  # survol de la liste de droite : la ligne visée est mise en évidence
            h = self.tree.winfo_height()
            if ry < 28:
                self.tree.yview_scroll(-1, "units")
            elif ry > h - 20:
                self.tree.yview_scroll(1, "units")
            self._show_drop_bar(rx, ry)
        else:
            self._hide_drop_bar()
            if 0 <= e.x < self.ref_tree.winfo_width():
                h = self.ref_tree.winfo_height()
                if e.y < 28:
                    self.ref_tree.yview_scroll(-1, "units")
                elif e.y > h - 20:
                    self.ref_tree.yview_scroll(1, "units")

    def _ref_release(self, e):
        self.ref_tree.configure(cursor="")
        self._ghost_hide()
        self._hide_drop_bar()
        row0, dragged = self._rdrag, self._rdragged
        self._rdrag, self._rdragged = None, False
        if not row0 or self.busy:
            return
        sel = self.ref_tree.selection()
        if not dragged:
            if row0 in sel and len(sel) > 1 and not (e.state & 0x0005):
                self.ref_tree.selection_set(row0)
            return
        inside, rx, ry = self._inside_right(e)
        if not inside:
            self._restore_right_selection()
            return
        self.drop_from_ref([self.original_items[i] for i in sorted(int(x) for x in sel)], rx, ry)

    def drop_from_ref(self, ref_items, rx, ry):
        row, after, to_start, _ = self._drop_spot(rx, ry)
        res = compute_drop(self.items, self.removed, ref_items, row, after, to_start)
        if not res:
            self._restore_right_selection()
            return
        self.push_undo()
        self.items, self.removed, block = res
        self.refresh(block)

    def _ref_locate(self, e):
        row = self.ref_tree.identify_row(e.y)
        if not row or self.busy:
            return
        iid = self.original_items[int(row)]["playlist_item_id"]
        for i, it in enumerate(self.items):
            if it["playlist_item_id"] == iid:
                self.tree.selection_set(str(i))
                self.tree.see(str(i))
                self.tree.focus(str(i))
                return
        self.status_var.set(tr("Cette vidéo a été retirée de la liste de droite : glisse-la "
                               "pour la remettre."))

    # ------------------------------------------------------------ ajout de vidéos
    @idle
    def add_videos(self):
        if not self.yt or not self.playlist_id:
            messagebox.showinfo(tr("Ajouter une vidéo"), tr("Charge d'abord une playlist."))
            return
        ids, bad = extract_video_ids(self.add_var.get())
        if not ids and not bad:
            return
        if bad:
            messagebox.showwarning(tr("Non reconnu"), tr("Ces éléments ne sont ni un ID ni un lien YouTube :\n") + "\n".join(bad))
        have = {it["video_id"] for it in self.items}
        dup = [i for i in ids if i in have]
        ids = [i for i in ids if i not in have]
        if dup:
            messagebox.showinfo(tr("Déjà présentes"), tr("Déjà dans la playlist (ignorées) :\n") + "\n".join(dup))
        if not ids:
            return
        self.run_job(lambda report: fetch_titles(self.yt, ids),
                     lambda titles: self._videos_fetched(ids, titles), tr("Récupération des titres…"))

    def _videos_fetched(self, ids, titles):
        added = [new_item(i, titles[i], None, True, "", CHANNELS.get(i, "")) for i in ids if i in titles]
        lost = [i for i in ids if i not in titles]
        if lost:
            messagebox.showwarning(tr("Vidéo introuvable"),
                                   tr("Ces vidéos n'existent pas ou sont privées :\n") + "\n".join(lost))
        if not added:
            return
        sel = self.selected_indices()
        at = sel[-1] + 1 if sel else len(self.items)
        self._set_items(self.items[:at] + added + self.items[at:], added)
        self.add_var.set("")

    # ------------------------------------------------------------ import / export texte
    @idle
    def import_order(self):
        if not self.playlist_id:
            messagebox.showinfo(tr("Importer"), tr("Charge d'abord une playlist."))
            return
        path = filedialog.askopenfilename(title=tr("Fichier d'ordre (ex : newplaylist.txt)"),
                                          filetypes=[(tr("Texte"), "*.txt"), (tr("Tous"), "*.*")])
        if not path:
            return
        try:
            ids = read_order_file(path)
        except OSError as e:
            messagebox.showerror(tr("Erreur"), str(e))
            return
        known = {it["video_id"] for it in self.items}
        unknown = [i for i in dict.fromkeys(ids) if i not in known and RAW_ID.fullmatch(i)]
        if unknown and messagebox.askyesno(
                tr("Vidéos absentes de la playlist"),
                tr("{0} vidéo(s) du fichier ne sont pas dans la playlist.\nLes "
                   "ajouter ?", len(unknown))):
            self.run_job(lambda report: fetch_titles(self.yt, unknown),
                         lambda titles: self._apply_import(ids, titles), tr("Récupération des titres…"))
        else:
            self._apply_import(ids, {})

    def _apply_import(self, ids, titles):
        result, n_rest, _ = arrange(self.items, ids, titles)
        self._set_items(result, [])
        if n_rest:
            self.status_var.set(self.status_var.get() + tr(" · {0} absentes du fichier (placées à la fin)", n_rest))

    @idle
    def export_list(self):
        if not self.items:
            return
        path = filedialog.asksaveasfilename(title=tr("Exporter la liste"), defaultextension=".txt",
                                            initialfile="playlistactuelle.txt", filetypes=[(tr("Texte"), "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                for it in self.items:
                    f.write(f"{it['video_id']} | {it['title']}\n")

    # ------------------------------------------------------------ application sur YouTube
    @idle
    def apply(self):
        if not self.yt or not self.playlist_id:
            return
        if not self.is_dirty():
            messagebox.showinfo(tr("Appliquer"), tr("Aucune modification à appliquer."))
            return
        items, removed = list(self.items), list(self.removed)
        self.run_job(lambda report: build_plan(self.yt, self.playlist_id, items, removed, report),
                     self._confirm_plan, tr("Comparaison avec la playlist en ligne…"))

    def _confirm_plan(self, plan):
        n = len(plan["deletes"]) + len(plan["moves"]) + len(plan["inserts"])
        if n == 0:
            messagebox.showinfo(tr("Appliquer"), tr("La playlist en ligne est déjà dans cet état."))
            self.removed = []
            self.load_playlist(pid=self.playlist_id)
            return
        lines = []
        if plan["inserts"]:
            lines.append(tr("• {0} vidéo(s) à ajouter", len(plan['inserts'])))
        if plan["moves"]:
            lines.append(tr("• {0} déplacement(s)", len(plan['moves'])))
        if plan["deletes"]:
            lines.append(tr("• {0} vidéo(s) à RETIRER de la playlist", len(plan['deletes'])))
        if plan["missing"]:
            lines.append(tr("({0} vidéo(s) de ta liste n'existent plus en ligne : ignorées)", plan['missing']))
        if plan["extras"]:
            lines.append(tr("({0} vidéo(s) ajoutée(s) ailleurs : conservées à la fin)", plan['extras']))
        cost = n * UNIT_COST
        left = QUOTA.remaining()
        note = ""
        if cost > left:
            note = (tr("\n\nCela dépasse ce qu'il te reste aujourd'hui : le programme "
                       "s'arrêtera quand le quota sera atteint, puis tu pourras "
                       "reprendre après la remise à zéro (minuit heure du Pacifique, 9h "
                       "en France)."))
        if not messagebox.askyesno(tr("Appliquer sur YouTube"),
                                   "\n".join(lines) + tr("\n\nCoût estimé : {0} unités. Il te reste environ {1} sur {2} "
                                                         "aujourd'hui (estimation).{3}\n\nContinuer ?", cost, left, QUOTA.limit, note)):
            return
        try:  # sauvegarde automatique de l'ordre en ligne avant de le modifier
            save_order(self.account, self.playlist_id, self.playlist_title, plan["live_before"],
                       tr("Avant application"), "auto")
        except OSError:
            pass
        self.applying = True
        self.run_job(lambda report: execute_plan(self.yt, self.playlist_id, plan, report),
                     self._applied, tr("Application des modifications…"))

    def _applied(self, _):
        self.applying = False
        try:
            os.remove(self.draft_path())
        except OSError:
            pass
        self.removed = []
        messagebox.showinfo(tr("Terminé"), tr("La playlist a été mise à jour."))
        self.load_playlist(pid=self.playlist_id)

    # ------------------------------------------------------------ ordres enregistrés
    @idle
    def save_order_dialog(self, _=None):
        if not self.playlist_id or not self.items:
            messagebox.showinfo(tr("Enregistrer l'ordre"), tr("Charge d'abord une playlist."))
            return
        name = simpledialog.askstring(tr("Enregistrer l'ordre"), tr("Nom de cet ordre :"), parent=self,
                                      initialvalue=tr("Ordre du ") + datetime.now().strftime("%d-%m-%Y"))
        if not name or not name.strip():
            return
        save_order(self.account, self.playlist_id, self.playlist_title, self.items, name.strip(), "manuel")
        self.status_var.set(tr("Ordre « {0} » enregistré ({1} vidéos).", name.strip(), len(self.items)))

    @idle
    def restore_order_dialog(self):
        if not self.playlist_id:
            messagebox.showinfo(tr("Restaurer un ordre"), tr("Charge d'abord une playlist."))
            return
        orders = list_orders(self.account, self.playlist_id)
        if not orders:
            messagebox.showinfo(tr("Restaurer un ordre"),
                                tr("Aucun ordre enregistré pour cette playlist.\n\nUn ordre est "
                                   "enregistré automatiquement avant chaque « Appliquer », ou à la "
                                   "demande avec Ordre ▸ Enregistrer l'ordre actuel."))
            return
        win = tk.Toplevel(self)
        win.title(tr("Restaurer un ordre"))
        win.geometry("700x340")
        win.transient(self)
        frame = ttk.Frame(win, padding=10)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=tr("Choisis l'ordre à restaurer (rien n'est envoyé à YouTube avant "
                                 "« Appliquer ») :")
                  ).pack(anchor="w")
        lb = tk.Listbox(frame, exportselection=False, activestyle="none")
        lb.pack(fill="both", expand=True, pady=8)
        for _, d in orders:
            kind = "auto" if d.get("kind") == "auto" else "manuel"
            lb.insert("end", f"{d.get('date', '?')}   [{kind}]   {d.get('name', '')}   "
                             f"({len(d.get('videos', []))} vidéos)")
        lb.selection_set(0)
        btns = ttk.Frame(frame)
        btns.pack(fill="x")

        def chosen():
            s = lb.curselection()
            return s[0] if s else None

        def do_restore(_=None):
            i = chosen()
            if i is None:
                return
            win.destroy()
            self._restore_order(orders[i][1])

        def do_delete():
            i = chosen()
            if i is None or not messagebox.askyesno(tr("Supprimer"), tr("Supprimer cet ordre enregistré ?"), parent=win):
                return
            try:
                os.remove(orders[i][0])
            except OSError:
                pass
            orders.pop(i)
            lb.delete(i)
            if orders:
                lb.selection_set(min(i, len(orders) - 1))

        ttk.Button(btns, text=tr("Restaurer"), command=do_restore).pack(side="left")
        ttk.Button(btns, text=tr("Supprimer"), command=do_delete).pack(side="left", padx=6)
        ttk.Button(btns, text=tr("Fermer"), command=win.destroy).pack(side="right")
        lb.bind("<Double-1>", do_restore)
        try:
            win.wait_visibility()
            win.grab_set()
        except tk.TclError:
            pass

    def _restore_order(self, data):
        ids = [v["video_id"] for v in data.get("videos", [])]
        result, n_rest, n_ignored = arrange(self.items, ids)
        self._set_items(result, [])
        lines = [tr("Ordre « {0} » restauré. Il n'est pas encore appliqué sur "
                    "YouTube.", data.get('name', ''))]
        if n_rest:
            lines.append(tr("• {0} vidéo(s) ajoutée(s) depuis cet enregistrement : placées à "
                            "la fin.", n_rest))
        if n_ignored:
            lines.append(tr("• {0} vidéo(s) de l'enregistrement ne sont plus dans la "
                            "playlist : ignorées.", n_ignored))
        messagebox.showinfo(tr("Ordre restauré"), "\n".join(lines))

    def _shortcut(self, fn):
        """Raccourci clavier : inactif quand on tape dans un champ de saisie."""
        def handler(event=None):
            try:
                if isinstance(self.focus_get(), (ttk.Entry, ttk.Combobox)):
                    return None
            except KeyError:
                pass
            fn()
            return "break"
        return handler

    # ------------------------------------------------------------ fermeture
    @idle
    def change_language(self):
        code = self.lang_var.get()
        if code == LANG:
            return
        if self.is_dirty() and not messagebox.askyesno(
                tr("Langue"), tr("Changer la langue redémarre le programme.\n"
                                 "Les modifications non appliquées seront perdues. Continuer ?")):
            self.lang_var.set(LANG)
            return
        self.cfg["lang"] = code
        save_config(self.cfg)
        self.restart()

    def restart(self):
        """Relance le programme (la langue est lue au démarrage)."""
        cmd = [sys.executable] + ([] if getattr(sys, "frozen", False)
                                  else [os.path.abspath(sys.argv[0])] + sys.argv[1:])
        try:
            subprocess.Popen(cmd)
        except OSError:
            messagebox.showinfo(tr("Langue"), tr("Redémarre le programme pour appliquer la langue."))
            return
        self.destroy()

    def show_help(self, tab=0):
        w = getattr(self, "_help", None)
        if w is not None and w.winfo_exists():
            w.lift()
            w.render(select=tab)
            return
        self._help = HelpWindow(self, tab)

    def update_quota_label(self):
        used, limit = QUOTA.used(), QUOTA.limit
        fmt = lambda n: f"{n:,}".replace(",", "\u202f")
        self.quota_var.set(tr("Quota estimé : {0} / {1}", fmt(used), fmt(limit)))
        ratio = used / limit if limit else 0
        self.quota_label.configure(foreground="#c0392b" if ratio >= 1 else "#d35400" if ratio >= 0.8 else "#555555")

    @idle
    def edit_quota_limit(self):
        n = simpledialog.askinteger(tr("Limite de quota"),
                                    tr("Quota quotidien de ton projet Google (10 000 par défaut) :"),
                                    initialvalue=QUOTA.limit, minvalue=1, maxvalue=100000000, parent=self)
        if n:
            self.cfg["quota_limit"] = n
            save_config(self.cfg)
            QUOTA.set_project(QUOTA.key, n)
            self.update_quota_label()

    def on_close(self):
        if self.busy and not messagebox.askyesno(tr("Quitter"), tr("Une opération est en cours. Quitter quand même ?")):
            return
        if self.is_dirty() and not self.busy and not messagebox.askyesno(
                tr("Quitter"), tr("Des modifications ne sont pas appliquées. Quitter quand même ?")):
            return
        self.destroy()


if __name__ == "__main__":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)  # affichage net sous Windows
    except Exception:
        pass
    App().mainloop()
