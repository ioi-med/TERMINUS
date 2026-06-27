# 🤖 TERMINUS — Agent IA Local

<div align="center">

```
████████╗███████╗██████╗ ███╗   ███╗██╗███╗   ██╗██╗   ██╗███████╗
╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║████╗  ██║██║   ██║██╔════╝
   ██║   █████╗  ██████╔╝██╔████╔██║██║██╔██╗ ██║██║   ██║███████╗
   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██║╚██╗██║██║   ██║╚════██║
   ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║ ╚████║╚██████╔╝███████║
   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚══════╝
```

**Agent IA Local • 48+ Compétences • Aucune API requise • 100% Hors-Ligne**

</div>

---

## ✨ Fonctionnalités

TERMINUS est un agent IA local qui fonctionne **entièrement hors-ligne**, sans aucune clé API externe. Il comprend le langage naturel en français et peut exécuter **48+ actions** sur votre ordinateur.

### 📁 Fichiers & Dossiers
| Commande | Description |
|----------|-------------|
| `créer fichier rapport.txt` | Créer un nouveau fichier |
| `créer dossier projets` | Créer un nouveau dossier |
| `supprimer ancien.txt` | Supprimer fichier/dossier |
| `renommer old.txt en new.txt` | Renommer |
| `lister C:\Users` | Lister le contenu d'un dossier |
| `rechercher photo dans C:\Users` | Rechercher des fichiers |
| `copier a.txt vers b.txt` | Copier |
| `déplacer a.txt vers dossier/` | Déplacer |
| `lire config.txt` | Lire un fichier |
| `écrire "Hello" dans test.txt` | Écrire dans un fichier |
| `arborescence .` | Arborescence d'un dossier |
| `taille du dossier` | Taille totale d'un dossier |
| `chercher texte "TODO" dans src/` | Grep dans les fichiers |

### 📦 Compression
| Commande | Description |
|----------|-------------|
| `compresser dossier/` | Créer un ZIP |
| `décompresser archive.zip` | Extraire un ZIP |

### 🚀 Applications
| Commande | Description |
|----------|-------------|
| `ouvrir chrome` | Lancer une application |
| `fermer notepad` | Fermer une application |
| `processus` | Lister les processus |
| `tuer 1234` | Tuer un processus par PID |

### 💻 Système
| Commande | Description |
|----------|-------------|
| `système` | Infos système complètes |
| `cpu` | Informations détaillées du CPU |
| `uptime` | Temps de fonctionnement |
| `utilisateurs` | Lister les utilisateurs locaux |
| `disques` | Utilisation des disques |
| `screenshot` | Capture d'écran |
| `verrouiller` | Verrouiller le PC |
| `éteindre` | Éteindre le PC |
| `redémarrer` | Redémarrer |
| `veille` | Mettre en veille |
| `volume mute/up/down` | Contrôle du volume |
| `fond d'écran image.jpg` | Changer le wallpaper |
| `vider corbeille` | Vider la corbeille |

### 🌐 Réseau
| Commande | Description |
|----------|-------------|
| `ip` | Adresses IP |
| `ping google.com` | Test de connexion |
| `wifi` | Infos WiFi |
| `ouvrir site github.com` | Ouvrir un site web |

### 🔐 Sécurité & Données
| Commande | Description |
|----------|-------------|
| `lire presse papier` | Lire le presse-papier |
| `copier <texte>` | Copier dans le presse-papier |
| `vider presse papier` | Vider le presse-papier |
| `generer mot de passe <taille>` | Créer un mot de passe fort |
| `generer uuid` | Générer un UUID v4 unique |
| `encoder base64 <texte>` | Encoder en Base64 |
| `decoder base64 <texte>` | Décoder du Base64 |
| `url encode <texte>` | Encoder une URL |
| `url decode <texte>` | Décoder une URL |
| `hash <algo> de <fichier>` | Calculer le hash d'un fichier |
| `ports` | Lister les ports réseau ouverts |
| `vider dns` | Vider le cache DNS |
| `env` | Lister les variables d'environnement |

### 🔧 Utilitaires
| Commande | Description |
|----------|-------------|
| `date` / `heure` | Date et heure |
| `calculer 2^10 + sqrt(144)` | Calculatrice |
| `noter Acheter du pain` | Sauvegarder une note |
| `notes` | Voir les notes |
| `supprimer note 1` | Supprimer une note |
| `rappel "Meeting" dans 300` | Rappel dans 5 minutes |
| `aide` | Liste des commandes |

---

## 🚀 Installation

### 🪟 Windows
```powershell
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer TERMINUS
python main.py
```

### 🍎 macOS
```bash
# 1. Installer les dépendances
pip3 install -r requirements.txt

# 2. Lancer TERMINUS
python3 main.py
```

C'est tout ! **Aucune configuration nécessaire.** Aucune clé API. Aucun compte.

## 🔒 Sécurité

- **100% local** — Rien n'est envoyé sur internet
- **Confirmation** — Les actions dangereuses (supprimer, éteindre...) demandent confirmation
- **Calculatrice sécurisée** — L'évaluation mathématique est sandboxée

## 🛠️ Dépendances

| Package | Utilité |
|---------|---------|
| `rich` | Interface terminal magnifique |
| `psutil` | Monitoring système |
| `Pillow` | Captures d'écran |

---

<div align="center">

**Créé par M. Mehdi TANNOUBI**

**100% Local, 0% Cloud — 48+ Compétences**

</div>
