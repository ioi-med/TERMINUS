"""
TERMINUS — Module de compétences (Skills)
Toutes les 35+ actions que l'agent peut exécuter sur le système.
Aucune clé API requise — tout fonctionne en local.
"""

import os
import sys
import json
import math
import string
import random
import hashlib
import uuid
import base64
import urllib.parse
import urllib.request
import shutil
import socket
import zipfile
import ctypes
import platform
import subprocess
import webbrowser
import datetime
import threading
import re
import time
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None

try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None


# ══════════════════════════════════════════════════════════════
#  📁 FICHIERS & DOSSIERS
# ══════════════════════════════════════════════════════════════

def creer_fichier(chemin: str, contenu: str = "") -> dict:
    """Créer un nouveau fichier avec contenu optionnel."""
    try:
        path = Path(chemin)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contenu, encoding='utf-8')
        return {"success": True, "message": f"✅ Fichier créé : {chemin}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def creer_dossier(chemin: str) -> dict:
    """Créer un nouveau dossier (avec sous-dossiers si nécessaire)."""
    try:
        os.makedirs(chemin, exist_ok=True)
        return {"success": True, "message": f"✅ Dossier créé : {chemin}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def supprimer(chemin: str) -> dict:
    """Supprimer un fichier ou dossier."""
    try:
        p = Path(chemin)
        if p.is_file():
            p.unlink()
            return {"success": True, "message": f"✅ Fichier supprimé : {chemin}"}
        elif p.is_dir():
            shutil.rmtree(chemin)
            return {"success": True, "message": f"✅ Dossier supprimé : {chemin}"}
        else:
            return {"success": False, "message": f"❌ Chemin introuvable : {chemin}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def renommer(ancien: str, nouveau: str) -> dict:
    """Renommer un fichier ou dossier."""
    try:
        os.rename(ancien, nouveau)
        return {"success": True, "message": f"✅ Renommé : {ancien} → {nouveau}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def lister_dossier(chemin: str = ".") -> dict:
    """Lister le contenu d'un dossier avec détails."""
    try:
        items = []
        for entry in os.scandir(chemin):
            try:
                stat = entry.stat()
                taille = stat.st_size
                # Formater la taille
                if taille < 1024:
                    taille_str = f"{taille} o"
                elif taille < 1024 * 1024:
                    taille_str = f"{taille / 1024:.1f} Ko"
                elif taille < 1024 * 1024 * 1024:
                    taille_str = f"{taille / (1024**2):.1f} Mo"
                else:
                    taille_str = f"{taille / (1024**3):.1f} Go"

                items.append({
                    "Nom": entry.name,
                    "Type": "📁 Dossier" if entry.is_dir() else "📄 Fichier",
                    "Taille": taille_str if not entry.is_dir() else "-",
                    "Modifié": datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%d/%m/%Y %H:%M")
                })
            except (PermissionError, OSError):
                items.append({
                    "Nom": entry.name,
                    "Type": "⚠️ Inconnu",
                    "Taille": "-",
                    "Modifié": "-"
                })
        items.sort(key=lambda x: (x["Type"] != "📁 Dossier", x["Nom"].lower()))
        return {"success": True, "message": f"✅ {len(items)} éléments dans {os.path.abspath(chemin)}", "data": items}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def rechercher_fichier(nom: str, dossier: str = ".") -> dict:
    """Rechercher des fichiers par nom dans un dossier (récursif)."""
    try:
        resultats = []
        nom_lower = nom.lower()
        for root, dirs, files in os.walk(dossier):
            for f in files:
                if nom_lower in f.lower():
                    resultats.append(os.path.join(root, f))
            if len(resultats) >= 50:
                break
        return {"success": True, "message": f"✅ {len(resultats)} fichier(s) trouvé(s)", "data": resultats}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def copier_fichier(source: str, destination: str) -> dict:
    """Copier un fichier ou dossier."""
    try:
        if os.path.isdir(source):
            shutil.copytree(source, destination)
        else:
            os.makedirs(os.path.dirname(destination) or '.', exist_ok=True)
            shutil.copy2(source, destination)
        return {"success": True, "message": f"✅ Copié : {source} → {destination}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def deplacer_fichier(source: str, destination: str) -> dict:
    """Déplacer un fichier ou dossier."""
    try:
        shutil.move(source, destination)
        return {"success": True, "message": f"✅ Déplacé : {source} → {destination}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def lire_fichier(chemin: str) -> dict:
    """Lire le contenu d'un fichier texte."""
    try:
        contenu = Path(chemin).read_text(encoding='utf-8', errors='replace')
        if len(contenu) > 5000:
            contenu = contenu[:5000] + "\n\n... [tronqué — fichier trop long]"
        return {"success": True, "message": f"✅ Contenu de {chemin}", "data": contenu}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def ecrire_fichier(chemin: str, contenu: str, mode: str = "w") -> dict:
    """Écrire ou ajouter du texte dans un fichier."""
    try:
        os.makedirs(os.path.dirname(chemin) or '.', exist_ok=True)
        with open(chemin, mode, encoding='utf-8') as f:
            f.write(contenu)
        action = "ajouté à" if mode == "a" else "écrit dans"
        return {"success": True, "message": f"✅ Texte {action} : {chemin}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def arborescence(chemin: str = ".", profondeur: int = 3) -> dict:
    """Afficher l'arborescence d'un dossier."""
    try:
        lines = []

        def _tree(path, prefix, level):
            if level >= profondeur:
                return
            try:
                entries = sorted(os.scandir(path), key=lambda e: (not e.is_dir(), e.name.lower()))
            except PermissionError:
                lines.append(f"{prefix}⚠️ [accès refusé]")
                return
            for i, entry in enumerate(entries):
                is_last = (i == len(entries) - 1)
                connector = "└── " if is_last else "├── "
                icon = "📁" if entry.is_dir() else "📄"
                lines.append(f"{prefix}{connector}{icon} {entry.name}")
                if entry.is_dir():
                    extension = "    " if is_last else "│   "
                    _tree(entry.path, prefix + extension, level + 1)

        lines.append(f"📂 {os.path.basename(os.path.abspath(chemin))}")
        _tree(chemin, "", 0)
        return {"success": True, "message": "✅ Arborescence", "data": "\n".join(lines)}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def taille_dossier(chemin: str) -> dict:
    """Calculer la taille totale d'un dossier."""
    try:
        total = 0
        fichiers = 0
        dossiers = 0
        for root, dirs, files in os.walk(chemin):
            dossiers += len(dirs)
            for f in files:
                fichiers += 1
                try:
                    total += os.path.getsize(os.path.join(root, f))
                except OSError:
                    pass

        # Formater la taille
        taille_str = f"{total} o"
        for unit in ['o', 'Ko', 'Mo', 'Go', 'To']:
            if total < 1024:
                taille_str = f"{total:.2f} {unit}"
                break
            total /= 1024

        return {"success": True, "message": f"✅ Taille de {chemin} : {taille_str} ({fichiers} fichiers, {dossiers} dossiers)"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def rechercher_texte(texte: str, chemin: str = ".", extension: str = None) -> dict:
    """Rechercher du texte dans les fichiers d'un dossier (grep-like)."""
    try:
        resultats = []
        texte_lower = texte.lower()
        for root, dirs, files in os.walk(chemin):
            for f in files:
                if extension and not f.endswith(extension):
                    continue
                filepath = os.path.join(root, f)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as fh:
                        for i, line in enumerate(fh, 1):
                            if texte_lower in line.lower():
                                resultats.append({
                                    "Fichier": filepath,
                                    "Ligne": i,
                                    "Contenu": line.strip()[:100]
                                })
                                if len(resultats) >= 30:
                                    return {"success": True, "message": f"✅ 30+ résultats trouvés (limité)", "data": resultats}
                except (PermissionError, IsADirectoryError):
                    continue
        return {"success": True, "message": f"✅ {len(resultats)} résultat(s) trouvé(s)", "data": resultats}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


# ══════════════════════════════════════════════════════════════
#  📦 COMPRESSION
# ══════════════════════════════════════════════════════════════

def compresser(chemin: str, archive: str = None) -> dict:
    """Compresser fichier(s) ou dossier en ZIP."""
    try:
        if archive is None:
            archive = chemin.rstrip('/\\') + ".zip"
        with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as zf:
            if os.path.isdir(chemin):
                for root, dirs, files in os.walk(chemin):
                    for f in files:
                        filepath = os.path.join(root, f)
                        arcname = os.path.relpath(filepath, os.path.dirname(chemin))
                        zf.write(filepath, arcname)
            else:
                zf.write(chemin, os.path.basename(chemin))
        return {"success": True, "message": f"✅ Archive créée : {archive}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def decompresser(archive: str, destination: str = None) -> dict:
    """Décompresser une archive ZIP."""
    try:
        if destination is None:
            destination = os.path.splitext(archive)[0]
        with zipfile.ZipFile(archive, 'r') as zf:
            zf.extractall(destination)
        return {"success": True, "message": f"✅ Archive extraite dans : {destination}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


# ══════════════════════════════════════════════════════════════
#  🚀 APPLICATIONS & PROCESSUS
# ══════════════════════════════════════════════════════════════

def ouvrir_application(nom: str) -> dict:
    """Ouvrir une application par son nom."""
    # Mapping des noms courants → exécutables Windows
    apps = {
        "notepad": "notepad.exe", "bloc-notes": "notepad.exe", "bloc notes": "notepad.exe",
        "calculatrice": "calc.exe", "calc": "calc.exe", "calculette": "calc.exe",
        "explorateur": "explorer.exe", "explorer": "explorer.exe",
        "paint": "mspaint.exe", "cmd": "cmd.exe",
        "terminal": "wt.exe", "powershell": "powershell.exe",
        "gestionnaire": "taskmgr.exe", "task manager": "taskmgr.exe", "taskmgr": "taskmgr.exe",
        "paramètres": "ms-settings:", "parametres": "ms-settings:", "settings": "ms-settings:",
        "chrome": "chrome.exe", "firefox": "firefox.exe", "edge": "msedge.exe",
        "word": "winword.exe", "excel": "excel.exe", "powerpoint": "powerpnt.exe",
        "outlook": "outlook.exe",
        "code": "code.exe", "vscode": "code.exe", "vs code": "code.exe",
        "snip": "snippingtool.exe", "capture d'écran": "snippingtool.exe",
        "discord": "discord.exe", "spotify": "spotify.exe", "steam": "steam.exe",
    }
    try:
        nom_lower = nom.lower().strip()
        exe = apps.get(nom_lower, nom_lower if '.' in nom_lower else nom_lower + ".exe")

        if exe.startswith("ms-"):
            os.system(f'start {exe}')
        else:
            subprocess.Popen(exe, shell=True)

        return {"success": True, "message": f"✅ Application lancée : {nom}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Impossible d'ouvrir {nom} : {e}"}


def fermer_application(nom: str) -> dict:
    """Fermer une application par son nom."""
    try:
        nom_lower = nom.lower().strip()
        killed = False
        if psutil:
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    if nom_lower in proc.info['name'].lower():
                        proc.kill()
                        killed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        if not killed:
            result = subprocess.run(['taskkill', '/IM', f'{nom}.exe', '/F'],
                                    capture_output=True, text=True)
            if result.returncode != 0:
                result = subprocess.run(['taskkill', '/IM', nom, '/F'],
                                        capture_output=True, text=True)
            if result.returncode == 0:
                killed = True

        if killed:
            return {"success": True, "message": f"✅ Application fermée : {nom}"}
        else:
            return {"success": False, "message": f"❌ Application non trouvée : {nom}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def lister_processus(filtre: str = None) -> dict:
    """Lister les processus en cours d'exécution."""
    try:
        if not psutil:
            return {"success": False, "message": "❌ psutil non installé. Installe avec : pip install psutil"}

        procs = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
            try:
                info = proc.info
                if filtre and filtre.lower() not in info['name'].lower():
                    continue
                mem = info['memory_info'].rss / (1024 * 1024) if info['memory_info'] else 0
                procs.append({
                    "PID": str(info['pid']),
                    "Nom": info['name'],
                    "CPU": f"{info['cpu_percent']:.1f}%",
                    "RAM": f"{mem:.1f} Mo"
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        procs.sort(key=lambda x: float(x['RAM'].replace(' Mo', '')), reverse=True)
        procs = procs[:30]
        return {"success": True, "message": f"✅ Top {len(procs)} processus par RAM", "data": procs}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def tuer_processus(identifiant) -> dict:
    """Tuer un processus par PID ou nom."""
    try:
        if not psutil:
            return {"success": False, "message": "❌ psutil non installé"}

        identifiant = str(identifiant).strip()
        if identifiant.isdigit():
            proc = psutil.Process(int(identifiant))
            nom = proc.name()
            proc.kill()
            return {"success": True, "message": f"✅ Processus tué : {nom} (PID {identifiant})"}
        else:
            return fermer_application(identifiant)
    except psutil.NoSuchProcess:
        return {"success": False, "message": f"❌ Processus non trouvé : PID {identifiant}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


# ══════════════════════════════════════════════════════════════
#  💻 SYSTÈME
# ══════════════════════════════════════════════════════════════

def info_systeme() -> dict:
    """Afficher les informations complètes du système."""
    try:
        info = {
            "💻 OS": f"{platform.system()} {platform.release()} ({platform.version()})",
            "🏗️ Architecture": platform.machine(),
            "⚙️ Processeur": platform.processor() or "N/A",
            "🖥️ Nom du PC": platform.node(),
            "🐍 Python": platform.python_version(),
        }
        if psutil:
            mem = psutil.virtual_memory()
            info["💾 RAM Totale"] = f"{mem.total / (1024**3):.1f} Go"
            info["💾 RAM Utilisée"] = f"{mem.used / (1024**3):.1f} Go ({mem.percent}%)"
            info["💾 RAM Disponible"] = f"{mem.available / (1024**3):.1f} Go"
            info["🧮 CPU Cœurs"] = str(psutil.cpu_count(logical=False))
            info["🧮 CPU Threads"] = str(psutil.cpu_count(logical=True))
            info["🧮 CPU Usage"] = f"{psutil.cpu_percent(interval=1)}%"

            battery = psutil.sensors_battery()
            if battery:
                plug = "🔌 branché" if battery.power_plugged else "🔋 sur batterie"
                info["🔋 Batterie"] = f"{battery.percent}% {plug}"

            boot = datetime.datetime.fromtimestamp(psutil.boot_time())
            info["🕐 Démarrage"] = boot.strftime("%d/%m/%Y %H:%M:%S")
            uptime = datetime.datetime.now() - boot
            hours = int(uptime.total_seconds() // 3600)
            minutes = int((uptime.total_seconds() % 3600) // 60)
            info["⏱️ Uptime"] = f"{hours}h {minutes}min"

        return {"success": True, "message": "✅ Informations système", "data": info}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def usage_disque() -> dict:
    """Afficher l'utilisation de tous les disques."""
    try:
        if not psutil:
            return {"success": False, "message": "❌ psutil non installé"}

        disques = []
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disques.append({
                    "Disque": partition.device,
                    "Système": partition.fstype,
                    "Total": f"{usage.total / (1024**3):.1f} Go",
                    "Utilisé": f"{usage.used / (1024**3):.1f} Go",
                    "Libre": f"{usage.free / (1024**3):.1f} Go",
                    "Usage": f"{usage.percent}%"
                })
            except PermissionError:
                continue

        return {"success": True, "message": "✅ Usage des disques", "data": disques}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def capture_ecran(chemin: str = None) -> dict:
    """Prendre une capture d'écran et la sauvegarder."""
    try:
        if chemin is None:
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            chemin = os.path.join(os.path.expanduser("~"), "Desktop", f"screenshot_{ts}.png")

        if ImageGrab:
            img = ImageGrab.grab()
            img.save(chemin)
            return {"success": True, "message": f"✅ Capture d'écran sauvegardée : {chemin}"}
        else:
            # Fallback PowerShell
            ps_script = f'''
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap = New-Object System.Drawing.Bitmap($screen.Width, $screen.Height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
$bitmap.Save("{chemin}")
$graphics.Dispose()
$bitmap.Dispose()
'''
            subprocess.run(['powershell', '-Command', ps_script], capture_output=True)
            if os.path.exists(chemin):
                return {"success": True, "message": f"✅ Capture d'écran sauvegardée : {chemin}"}
            else:
                return {"success": False, "message": "❌ Échec de la capture (Pillow non installé)"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


# ══════════════════════════════════════════════════════════════
#  🌐 RÉSEAU
# ══════════════════════════════════════════════════════════════

def adresse_ip() -> dict:
    """Afficher les adresses IP (locale et publique)."""
    try:
        # IP locale
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(('8.8.8.8', 80))
            ip_locale = s.getsockname()[0]
        except Exception:
            ip_locale = socket.gethostbyname(socket.gethostname())
        finally:
            s.close()

        # IP publique via DNS (sans API)
        ip_publique = "Non disponible"
        try:
            result = subprocess.run(
                ['nslookup', 'myip.opendns.com', 'resolver1.opendns.com'],
                capture_output=True, text=True, timeout=5
            )
            for line in result.stdout.split('\n'):
                line = line.strip()
                if line.startswith('Address') and 'resolver' not in line.lower() and '#' not in line:
                    parts = line.split(':', 1)
                    if len(parts) > 1:
                        ip = parts[1].strip()
                        if ip and '.' in ip:
                            ip_publique = ip
        except Exception:
            pass

        info = {
            "🖥️ Hostname": socket.gethostname(),
            "🏠 IP Locale": ip_locale,
            "🌍 IP Publique": ip_publique
        }
        return {"success": True, "message": "✅ Adresses IP", "data": info}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def ping(hote: str = "google.com", count: int = 4) -> dict:
    """Tester la connexion réseau avec ping."""
    try:
        result = subprocess.run(
            ['ping', '-n', str(count), hote],
            capture_output=True, text=True, timeout=30
        )
        success = result.returncode == 0
        return {
            "success": success,
            "message": f"{'✅' if success else '❌'} Ping vers {hote}",
            "data": result.stdout
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "message": f"❌ Timeout — {hote} ne répond pas"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def info_wifi() -> dict:
    """Afficher les informations de connexion WiFi."""
    try:
        result = subprocess.run(
            ['netsh', 'wlan', 'show', 'interfaces'],
            capture_output=True, text=True, errors='replace'
        )
        if result.returncode == 0:
            info = {}
            for line in result.stdout.split('\n'):
                if ':' in line:
                    parts = line.split(':', 1)
                    key = parts[0].strip()
                    val = parts[1].strip()
                    if key and val:
                        info[key] = val
            if info:
                return {"success": True, "message": "✅ Informations WiFi", "data": info}
        return {"success": False, "message": "❌ Pas de WiFi détecté ou interface non disponible"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def ouvrir_site(url: str) -> dict:
    """Ouvrir un site web dans le navigateur par défaut."""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        webbrowser.open(url)
        return {"success": True, "message": f"✅ Site ouvert : {url}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


# ══════════════════════════════════════════════════════════════
#  🔌 CONTRÔLE SYSTÈME
# ══════════════════════════════════════════════════════════════

def verrouiller_pc() -> dict:
    """Verrouiller l'ordinateur."""
    try:
        ctypes.windll.user32.LockWorkStation()
        return {"success": True, "message": "✅ Ordinateur verrouillé"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def eteindre_pc(delai: int = 30) -> dict:
    """Éteindre l'ordinateur après un délai."""
    try:
        subprocess.run(['shutdown', '/s', '/t', str(delai)], check=True)
        return {"success": True, "message": f"✅ Extinction programmée dans {delai}s — Tape 'annuler extinction' pour annuler"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def redemarrer_pc(delai: int = 30) -> dict:
    """Redémarrer l'ordinateur après un délai."""
    try:
        subprocess.run(['shutdown', '/r', '/t', str(delai)], check=True)
        return {"success": True, "message": f"✅ Redémarrage programmé dans {delai}s — Tape 'annuler extinction' pour annuler"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def annuler_extinction() -> dict:
    """Annuler une extinction ou redémarrage programmé."""
    try:
        subprocess.run(['shutdown', '/a'], check=True)
        return {"success": True, "message": "✅ Extinction/redémarrage annulé"}
    except Exception as e:
        return {"success": False, "message": f"❌ Aucune extinction programmée ou erreur : {e}"}


def mettre_en_veille() -> dict:
    """Mettre l'ordinateur en veille."""
    try:
        subprocess.run(['rundll32.exe', 'powrprof.dll,SetSuspendState', '0,1,0'])
        return {"success": True, "message": "✅ Mise en veille..."}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def regler_volume(action: str = "mute") -> dict:
    """Régler le volume : mute, unmute, up, down."""
    try:
        actions_map = {
            "mute": 173, "muet": 173, "unmute": 173, "son": 173,
            "up": 175, "plus": 175, "augmenter": 175, "monter": 175,
            "down": 174, "moins": 174, "baisser": 174, "descendre": 174
        }

        code = actions_map.get(action.lower())
        if code is None:
            return {"success": False, "message": "❌ Action non reconnue. Utilise: mute, unmute, up, down"}

        ps = f'(New-Object -ComObject WScript.Shell).SendKeys([char]{code})'
        subprocess.run(['powershell', '-Command', ps], capture_output=True)

        labels = {
            "mute": "coupé", "muet": "coupé", "unmute": "réactivé", "son": "réactivé",
            "up": "augmenté", "plus": "augmenté", "augmenter": "augmenté", "monter": "augmenté",
            "down": "baissé", "moins": "baissé", "baisser": "baissé", "descendre": "baissé"
        }
        return {"success": True, "message": f"✅ Volume {labels.get(action.lower(), action)}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def changer_fond_ecran(chemin_image: str) -> dict:
    """Changer le fond d'écran du bureau."""
    try:
        chemin_abs = os.path.abspath(chemin_image)
        if not os.path.exists(chemin_abs):
            return {"success": False, "message": f"❌ Image non trouvée : {chemin_abs}"}

        SPI_SETDESKWALLPAPER = 0x0014
        ctypes.windll.user32.SystemParametersInfoW(SPI_SETDESKWALLPAPER, 0, chemin_abs, 3)
        return {"success": True, "message": f"✅ Fond d'écran changé : {chemin_abs}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def vider_corbeille() -> dict:
    """Vider la corbeille Windows."""
    try:
        subprocess.run(
            ['powershell', '-Command', 'Clear-RecycleBin -Force -ErrorAction SilentlyContinue'],
            capture_output=True
        )
        return {"success": True, "message": "✅ Corbeille vidée"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


# ══════════════════════════════════════════════════════════════
#  🔧 UTILITAIRES
# ══════════════════════════════════════════════════════════════

def date_heure() -> dict:
    """Afficher la date et l'heure actuelles."""
    now = datetime.datetime.now()
    jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
    mois_noms = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin',
                 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']

    return {
        "success": True,
        "message": f"📅 {jours[now.weekday()]} {now.day} {mois_noms[now.month-1]} {now.year} — 🕐 {now.strftime('%H:%M:%S')}"
    }


def calculer(expression: str) -> dict:
    """Calculer une expression mathématique (sécurisé, sandboxé)."""
    try:
        expr = expression.replace('^', '**').replace('×', '*').replace('÷', '/')
        expr = expr.replace(',', '.').replace('x', '*')

        # Sécurité : vérifier les caractères autorisés
        clean = expr
        safe_funcs = ['sqrt', 'sin', 'cos', 'tan', 'log', 'abs', 'pow', 'pi', 'ceil', 'floor', 'round']
        for func in safe_funcs:
            clean = clean.replace(func, '')

        allowed = set('0123456789+-*/().% e')
        if not all(c in allowed or c.isspace() for c in clean):
            return {"success": False, "message": "❌ Expression invalide. Caractères non autorisés détectés."}

        # Namespace sécurisé
        safe_dict = {
            'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'log': math.log, 'abs': abs, 'pow': pow, 'pi': math.pi, 'e': math.e,
            'ceil': math.ceil, 'floor': math.floor, 'round': round
        }

        resultat = eval(expr, {"__builtins__": {}}, safe_dict)
        return {"success": True, "message": f"🔢 {expression} = {resultat}"}
    except ZeroDivisionError:
        return {"success": False, "message": "❌ Division par zéro !"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur de calcul : {e}"}


# ── Notes persistantes ──

_NOTES_FILE = os.path.join(os.path.expanduser("~"), ".terminus_notes.json")


def _charger_notes():
    if os.path.exists(_NOTES_FILE):
        try:
            with open(_NOTES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def _sauvegarder_notes(notes):
    with open(_NOTES_FILE, 'w', encoding='utf-8') as f:
        json.dump(notes, f, ensure_ascii=False, indent=2)


def ajouter_note(texte: str) -> dict:
    """Ajouter une note rapide persistante."""
    try:
        notes = _charger_notes()
        note = {
            "id": len(notes) + 1,
            "texte": texte,
            "date": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        }
        notes.append(note)
        _sauvegarder_notes(notes)
        return {"success": True, "message": f"✅ Note #{note['id']} ajoutée : {texte}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def lister_notes() -> dict:
    """Afficher toutes les notes sauvegardées."""
    try:
        notes = _charger_notes()
        if not notes:
            return {"success": True, "message": "📝 Aucune note sauvegardée. Utilise 'noter <texte>' pour en créer une."}
        formatted = [{"#": n["id"], "Note": n["texte"], "Date": n["date"]} for n in notes]
        return {"success": True, "message": f"📝 {len(notes)} note(s)", "data": formatted}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def supprimer_note(note_id) -> dict:
    """Supprimer une note par son ID."""
    try:
        note_id = int(note_id)
        notes = _charger_notes()
        original_len = len(notes)
        notes = [n for n in notes if n['id'] != note_id]
        if len(notes) == original_len:
            return {"success": False, "message": f"❌ Note #{note_id} non trouvée"}
        _sauvegarder_notes(notes)
        return {"success": True, "message": f"✅ Note #{note_id} supprimée"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


def programmer_rappel(message: str, secondes) -> dict:
    """Programmer un rappel qui s'affichera après N secondes."""
    try:
        secondes = int(secondes)
        def _rappel():
            try:
                import winsound
                winsound.Beep(1000, 500)
            except Exception:
                pass
            # Notification Windows
            safe_message = message.replace("'", "''")
            ps = f'''
[reflection.assembly]::loadwithpartialname("System.Windows.Forms") | Out-Null
$notify = New-Object System.Windows.Forms.NotifyIcon
$notify.Icon = [System.Drawing.SystemIcons]::Information
$notify.BalloonTipTitle = "TERMINUS — Rappel"
$notify.BalloonTipText = '{safe_message}'
$notify.Visible = $True
$notify.ShowBalloonTip(5000)
Start-Sleep -Seconds 6
$notify.Dispose()
'''
            subprocess.run(['powershell', '-Command', ps], capture_output=True)
            print(f"\n🔔 RAPPEL : {message}")

        timer = threading.Timer(secondes, _rappel)
        timer.daemon = True
        timer.start()

        if secondes >= 3600:
            temps = f"{secondes // 3600}h {(secondes % 3600) // 60}min"
        elif secondes >= 60:
            temps = f"{secondes // 60} minute(s) et {secondes % 60} seconde(s)"
        else:
            temps = f"{secondes} seconde(s)"

        return {"success": True, "message": f"✅ Rappel programmé dans {temps} : {message}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}



# ══════════════════════════════════════════════════════════════
#  🔐 SÉCURITÉ & DONNÉES
# ══════════════════════════════════════════════════════════════

def lire_presse_papier() -> dict:
    """Lire le contenu du presse-papier."""
    try:
        res = subprocess.run(['powershell', '-Command', 'Get-Clipboard'], capture_output=True, text=True)
        return {"success": True, "message": "✅ Contenu du presse-papier", "data": res.stdout.strip()}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def ecrire_presse_papier(texte: str) -> dict:
    """Copier du texte dans le presse-papier."""
    try:
        process = subprocess.run(
            ['powershell', '-Command', '$input | Set-Clipboard'],
            input=texte, text=True, capture_output=True
        )
        return {"success": True, "message": "✅ Texte copié dans le presse-papier"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def generer_mot_de_passe(longueur: str = "16") -> dict:
    """Générer un mot de passe sécurisé et le copier."""
    try:
        l = int(longueur)
        chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>?"
        pwd = ''.join(random.choice(chars) for _ in range(l))
        ecrire_presse_papier(pwd)
        return {"success": True, "message": f"✅ Mot de passe généré (longueur {l}) et copié dans le presse-papier", "data": pwd}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def hash_fichier(algo: str, chemin: str) -> dict:
    """Calculer le hash d'un fichier (md5, sha1, sha256...)."""
    try:
        h = hashlib.new(algo.lower())
        with open(chemin, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                h.update(chunk)
        return {"success": True, "message": f"✅ Hash {algo.upper()} du fichier", "data": h.hexdigest()}
    except ValueError:
        return {"success": False, "message": f"❌ Algorithme inconnu : {algo}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def lister_ports_ouverts() -> dict:
    """Lister les ports réseau en écoute."""
    try:
        res = subprocess.run(['netstat', '-ano'], capture_output=True, text=True, errors='ignore')
        lines = res.stdout.split('\n')
        ports = []
        for line in lines:
            if 'LISTENING' in line:
                parts = line.split()
                if len(parts) >= 5:
                    ports.append({"Protocole": parts[0], "Adresse Locale": parts[1], "PID": parts[-1]})
        unique_ports = {p['Adresse Locale']: p for p in ports}.values()
        return {"success": True, "message": f"✅ {len(unique_ports)} ports en écoute", "data": list(unique_ports)[:30]}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def vider_cache_dns() -> dict:
    """Vider le cache DNS."""
    try:
        subprocess.run(['ipconfig', '/flushdns'], capture_output=True)
        return {"success": True, "message": "✅ Cache DNS vidé avec succès"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}



# ══════════════════════════════════════════════════════════════
#  NOUVELLES FONCTIONNALITES
# ══════════════════════════════════════════════════════════════

def generer_uuid() -> dict:
    """Générer un UUID v4 unique."""
    try:
        val = str(uuid.uuid4())
        return {"success": True, "message": "✅ UUID généré", "data": val}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def encoder_base64(texte: str) -> dict:
    """Encoder du texte en Base64."""
    try:
        encoded = base64.b64encode(texte.encode('utf-8')).decode('utf-8')
        return {"success": True, "message": "✅ Texte encodé en Base64", "data": encoded}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def decoder_base64(texte: str) -> dict:
    """Décoder du texte en Base64."""
    try:
        decoded = base64.b64decode(texte.encode('utf-8')).decode('utf-8')
        return {"success": True, "message": "✅ Texte décodé depuis Base64", "data": decoded}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def url_encode(texte: str) -> dict:
    """Encoder une chaîne pour une URL (URL encode)."""
    try:
        encoded = urllib.parse.quote(texte)
        return {"success": True, "message": "✅ Texte encodé pour URL", "data": encoded}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def url_decode(texte: str) -> dict:
    """Décoder une chaîne URL (URL decode)."""
    try:
        decoded = urllib.parse.unquote(texte)
        return {"success": True, "message": "✅ Texte décodé depuis URL", "data": decoded}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def lister_variables_environnement() -> dict:
    """Lister les variables d'environnement système."""
    try:
        env_vars = dict(os.environ)
        limited_env = {k: env_vars[k] for k in list(env_vars.keys())[:30]}
        return {"success": True, "message": f"✅ Variables d'environnement ({len(env_vars)} au total)", "data": limited_env}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def vider_presse_papier() -> dict:
    """Vider complètement le contenu du presse-papier."""
    try:
        subprocess.run(['powershell', '-Command', 'Set-Clipboard -Value $null'])
        return {"success": True, "message": "✅ Presse-papier vidé"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def info_cpu() -> dict:
    """Afficher des informations détaillées sur le CPU."""
    try:
        if not psutil:
            return {"success": False, "message": "❌ psutil non installé"}
        
        freq = psutil.cpu_freq()
        info = {
            "Modèle": platform.processor() or "N/A",
            "Cœurs physiques": str(psutil.cpu_count(logical=False)),
            "Cœurs logiques": str(psutil.cpu_count(logical=True)),
            "Utilisation globale": f"{psutil.cpu_percent(interval=1)}%",
        }
        if freq:
            info["Fréquence actuelle"] = f"{freq.current:.2f} MHz"
            info["Fréquence max"] = f"{freq.max:.2f} MHz"
            
        return {"success": True, "message": "✅ Informations CPU", "data": info}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def uptime() -> dict:
    """Afficher le temps de fonctionnement du système (uptime)."""
    try:
        if not psutil:
            return {"success": False, "message": "❌ psutil non installé"}
        
        boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
        now = datetime.datetime.now()
        delta = now - boot_time
        
        days = delta.days
        hours, remainder = divmod(delta.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        uptime_str = f"{days} jours, {hours} heures, {minutes} minutes" if days > 0 else f"{hours} heures, {minutes} minutes"
        
        return {"success": True, "message": "✅ Temps de fonctionnement", "data": {"Démarrage": boot_time.strftime("%d/%m/%Y %H:%M:%S"), "Uptime": uptime_str}}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def lister_utilisateurs() -> dict:
    """Lister les utilisateurs locaux de la machine."""
    try:
        result = subprocess.run(['net', 'user'], capture_output=True, text=True, errors='replace')
        if result.returncode != 0:
            return {"success": False, "message": "❌ Impossible de lister les utilisateurs via 'net user'."}
        
        lines = result.stdout.splitlines()
        users = []
        start_parsing = False
        for line in lines:
            if line.startswith('----'):
                start_parsing = True
                continue
            if start_parsing:
                if line.strip() == '' or line.startswith('La commande s'):
                    break
                parts = line.split()
                users.extend(parts)
                
        return {"success": True, "message": f"✅ {len(users)} utilisateurs trouvés", "data": users}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}


# ══════════════════════════════════════════════════════════════
#  🎁 NOUVEAUTES
# ══════════════════════════════════════════════════════════════

def meteo(ville: str) -> dict:
    """Afficher la météo pour une ville."""
    try:
        url = f"https://wttr.in/{urllib.parse.quote(ville)}?format=j1&lang=fr"
        req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.68.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        current = data['current_condition'][0]
        desc = current['lang_fr'][0]['value'] if 'lang_fr' in current else current['weatherDesc'][0]['value']
        
        meteo_dict = {
            "Température": f"{current['temp_C']} °C",
            "Ressenti": f"{current['FeelsLikeC']} °C",
            "Conditions": desc,
            "Humidité": f"{current['humidity']} %",
            "Vent": f"{current['windspeedKmph']} km/h ({current['winddir16Point']})"
        }
        return {"success": True, "message": f"🌤️ Météo pour {ville.capitalize()}", "data": meteo_dict}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur météo : {e}"}

def ip_publique() -> dict:
    """Récupérer l'adresse IP publique."""
    try:
        req = urllib.request.Request("https://api.ipify.org", headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            ip = response.read().decode('utf-8').strip()
        return {"success": True, "message": "🌍 Adresse IP publique", "data": ip}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def generer_qrcode(donnees: str) -> dict:
    """Générer un QR Code et le sauvegarder."""
    try:
        chemin = os.path.join(os.path.expanduser("~"), "Desktop", "qrcode.png")
        url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={urllib.parse.quote(donnees)}"
        urllib.request.urlretrieve(url, chemin)
        return {"success": True, "message": f"✅ QR Code généré sur le bureau : {chemin}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def raccourcir_url(url: str) -> dict:
    """Raccourcir une URL via TinyURL."""
    try:
        api_url = f"https://tinyurl.com/api-create.php?url={urllib.parse.quote(url)}"
        req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            short_url = response.read().decode('utf-8').strip()
        return {"success": True, "message": "✅ URL raccourcie", "data": short_url}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def text_to_speech(texte: str) -> dict:
    """Lire un texte à voix haute."""
    try:
        safe_text = texte.replace("'", "''").replace('"', '""')
        ps = f'''Add-Type -AssemblyName System.Speech; $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; $synth.Speak("{safe_text}")'''
        subprocess.Popen(['powershell', '-Command', ps])
        return {"success": True, "message": "🗣️ Lecture en cours..."}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def telecharger(url: str, destination: str = "") -> dict:
    """Télécharger un fichier depuis internet."""
    try:
        if not destination:
            destination = os.path.join(os.path.expanduser("~"), "Downloads", os.path.basename(urllib.parse.urlparse(url).path) or "downloaded_file")
        urllib.request.urlretrieve(url, destination)
        return {"success": True, "message": f"✅ Fichier téléchargé : {destination}"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def vider_temp() -> dict:
    """Vider les dossiers temporaires de Windows."""
    try:
        temp_dirs = [os.environ.get('TEMP'), os.environ.get('TMP'), r'C:\Windows\Temp']
        deleted = 0
        for d in temp_dirs:
            if d and os.path.exists(d):
                for root, dirs, files in os.walk(d):
                    for f in files:
                        try:
                            os.remove(os.path.join(root, f))
                            deleted += 1
                        except: pass
        return {"success": True, "message": f"✅ {deleted} fichiers temporaires supprimés."}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def tirage_au_sort(choix: str) -> dict:
    """Tirer au sort un élément parmi une liste."""
    try:
        elements = [c.strip() for c in choix.split(',') if c.strip()]
        if not elements:
            return {"success": False, "message": "❌ Fournis une liste séparée par des virgules."}
        gagnant = random.choice(elements)
        return {"success": True, "message": "🎲 Résultat du tirage au sort", "data": gagnant}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def blague() -> dict:
    """Raconter une blague."""
    blagues = [
        "Pourquoi les programmeurs confondent-ils Halloween et Noël ?\nParce que OCT 31 = DEC 25.",
        "Un développeur ne descend pas du métro au bon arrêt.\nIl a oublié le break;",
        "Il y a 10 types de personnes dans le monde : ceux qui comprennent le binaire et les autres.",
        "Que dit un développeur qui a réussi à faire fonctionner son code ?\n'Je ne sais pas comment, mais ça marche !'"
    ]
    return {"success": True, "message": "😂 Blague", "data": random.choice(blagues)}

def lancer_des(nombre: str = "1", faces: str = "6") -> dict:
    """Lancer un ou plusieurs dés."""
    try:
        n = int(nombre.strip())
        f = int(faces.strip())
        if n > 100 or f > 1000:
             return {"success": False, "message": "❌ Limite dépassée (max 100 dés, 1000 faces)."}
        resultats = [random.randint(1, f) for _ in range(n)]
        total = sum(resultats)
        details = ", ".join(map(str, resultats))
        return {"success": True, "message": f"🎲 Lancement de {n} dé(s) à {f} faces", "data": f"Total : {total} (Détails : {details})"}
    except Exception as e:
         return {"success": False, "message": f"❌ Erreur : {e}"}

# ── Aide ──

def aide() -> dict:
    """Afficher toutes les commandes disponibles."""
    commandes = {
        "📁 Fichiers & Dossiers": [
            ("créer fichier <chemin>", "Créer un nouveau fichier"),
            ("créer dossier <chemin>", "Créer un nouveau dossier"),
            ("supprimer <chemin>", "Supprimer fichier ou dossier"),
            ("renommer <ancien> en <nouveau>", "Renommer"),
            ("lister <dossier>", "Lister le contenu"),
            ("rechercher <nom> dans <dossier>", "Rechercher des fichiers"),
            ("copier <source> vers <dest>", "Copier"),
            ("déplacer <source> vers <dest>", "Déplacer"),
            ("lire <fichier>", "Lire un fichier"),
            ("écrire <texte> dans <fichier>", "Écrire dans un fichier"),
            ("arborescence <dossier>", "Arborescence d'un dossier"),
            ("taille <dossier>", "Taille d'un dossier"),
            ("chercher texte <texte> dans <dossier>", "Grep dans les fichiers"),
        ],
        "📦 Compression": [
            ("compresser <chemin>", "Créer un ZIP"),
            ("décompresser <archive>", "Extraire un ZIP"),
        ],
        "🚀 Applications": [
            ("ouvrir <app>", "Lancer une application"),
            ("fermer <app>", "Fermer une application"),
            ("processus", "Lister les processus"),
            ("tuer <pid ou nom>", "Terminer un processus"),
        ],
        "💻 Système": [
            ("système / info", "Informations système"),
            ("cpu", "Informations détaillées du CPU"),
            ("uptime", "Temps de fonctionnement"),
            ("utilisateurs", "Lister les utilisateurs locaux"),
            ("disques", "Usage des disques"),
            ("capture / screenshot", "Capture d'écran"),
            ("verrouiller", "Verrouiller le PC"),
            ("éteindre", "Éteindre le PC"),
            ("redémarrer", "Redémarrer le PC"),
            ("veille", "Mettre en veille"),
            ("volume <mute/up/down>", "Contrôle du volume"),
            ("fond d'écran <image>", "Changer le wallpaper"),
            ("vider corbeille", "Vider la corbeille"),
        ],
        "🌐 Réseau": [
            ("ip", "Afficher les adresses IP"),
            ("ping <hôte>", "Tester la connexion"),
            ("wifi", "Informations WiFi"),
            ("ouvrir site <url>", "Ouvrir un site web"),
        ],
        "🔐 Sécurité & Données": [
            ("lire presse papier", "Lire le presse-papier"),
            ("copier <texte>", "Copier dans le presse-papier"),
            ("vider presse papier", "Vider le presse-papier"),
            ("generer mot de passe <taille>", "Créer un mot de passe fort"),
            ("generer uuid", "Générer un UUID v4 unique"),
            ("encoder base64 <texte>", "Encoder en Base64"),
            ("decoder base64 <texte>", "Décoder du Base64"),
            ("url encode <texte>", "Encoder une URL"),
            ("url decode <texte>", "Décoder une URL"),
            ("hash <algo> de <fichier>", "Calculer le hash d'un fichier"),
            ("ports", "Lister les ports réseau ouverts"),
            ("vider dns", "Vider le cache DNS"),
            ("env", "Lister les variables d'environnement"),
        ],
        "🎁 Nouveautés": [
            ("meteo <ville>", "Afficher la météo"),
            ("ip publique", "Récupérer l'IP publique"),
            ("qrcode <donnees>", "Générer un QR Code"),
            ("raccourcir <url>", "Raccourcir une URL"),
            ("lire texte <texte>", "Lire un texte à voix haute"),
            ("telecharger <url>", "Télécharger un fichier"),
            ("vider temp", "Vider les dossiers temporaires"),
            ("tirage au sort <choix1,choix2...>", "Tirer au sort"),
            ("blague", "Raconter une blague"),
            ("lancer des", "Lancer des dés"),
        ],
        "🔧 Utilitaires": [
            ("date / heure", "Date et heure"),
            ("calculer <expression>", "Calculatrice"),
            ("noter <texte>", "Sauvegarder une note"),
            ("notes", "Voir les notes"),
            ("supprimer note <id>", "Supprimer une note"),
            ("rappel <message> dans <N>", "Programmer un rappel"),
            ("aide / help", "Afficher cette aide"),
        ]
    }
    return {"success": True, "message": "📚 Commandes disponibles _help", "data": commandes}


def executer_commande(commande: str) -> dict:
    """Exécuter une commande système brute (cmd/powershell)."""
    try:
        result = subprocess.run(
            commande, shell=True, capture_output=True, text=True, timeout=30
        )
        output = result.stdout + result.stderr
        return {
            "success": result.returncode == 0,
            "message": f"{'✅' if result.returncode == 0 else '❌'} Commande exécutée : {commande}",
            "data": output[:3000] if output else "(pas de sortie)"
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "message": "❌ Timeout — la commande a pris trop de temps"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}
