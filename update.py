import os

base_dir = os.path.dirname(os.path.abspath(__file__))
skills_path = os.path.join(base_dir, "core", "skills.py")
brain_path = os.path.join(base_dir, "core", "brain.py")

with open(skills_path, "r", encoding="utf-8") as f:
    skills_content = f.read()

# 1. Add imports
if "import string" not in skills_content:
    skills_content = skills_content.replace("import math\n", "import math\nimport string\nimport random\nimport hashlib\n")

# 2. Add new functions
new_functions = """
# ══════════════════════════════════════════════════════════════
#  🔐 SÉCURITÉ & DONNÉES
# ══════════════════════════════════════════════════════════════

def lire_presse_papier() -> dict:
    \"\"\"Lire le contenu du presse-papier.\"\"\"
    try:
        res = subprocess.run(['powershell', '-Command', 'Get-Clipboard'], capture_output=True, text=True)
        return {"success": True, "message": "✅ Contenu du presse-papier", "data": res.stdout.strip()}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def ecrire_presse_papier(texte: str) -> dict:
    \"\"\"Copier du texte dans le presse-papier.\"\"\"
    try:
        subprocess.run(['powershell', '-Command', f'Set-Clipboard -Value "{texte}"'])
        return {"success": True, "message": "✅ Texte copié dans le presse-papier"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def generer_mot_de_passe(longueur: str = "16") -> dict:
    \"\"\"Générer un mot de passe sécurisé et le copier.\"\"\"
    try:
        l = int(longueur)
        chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>?"
        pwd = ''.join(random.choice(chars) for _ in range(l))
        ecrire_presse_papier(pwd)
        return {"success": True, "message": f"✅ Mot de passe généré (longueur {l}) et copié dans le presse-papier", "data": pwd}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

def hash_fichier(algo: str, chemin: str) -> dict:
    \"\"\"Calculer le hash d'un fichier (md5, sha1, sha256...).\"\"\"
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
    \"\"\"Lister les ports réseau en écoute.\"\"\"
    try:
        res = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
        lines = res.stdout.split('\\n')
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
    \"\"\"Vider le cache DNS.\"\"\"
    try:
        subprocess.run(['ipconfig', '/flushdns'], capture_output=True)
        return {"success": True, "message": "✅ Cache DNS vidé avec succès"}
    except Exception as e:
        return {"success": False, "message": f"❌ Erreur : {e}"}

"""
if "lire_presse_papier" not in skills_content:
    skills_content = skills_content.replace("# ── Aide ──", new_functions + "\n# ── Aide ──")

# 3. Update aide() dict
if "🔐 Sécurité & Données" not in skills_content:
    aide_addition = """
        "🔐 Sécurité & Données": [
            ("lire presse papier", "Lire le presse-papier"),
            ("copier <texte>", "Copier dans le presse-papier"),
            ("generer mot de passe <taille>", "Créer un mot de passe fort"),
            ("hash <algo> de <fichier>", "Calculer le hash d'un fichier"),
            ("ports", "Lister les ports réseau ouverts"),
            ("vider dns", "Vider le cache DNS"),
        ],
        "🔧 Utilitaires":"""
    skills_content = skills_content.replace('"🔧 Utilitaires":', aide_addition.strip())

with open(skills_path, "w", encoding="utf-8") as f:
    f.write(skills_content)

# Now update brain.py
with open(brain_path, "r", encoding="utf-8") as f:
    brain_content = f.read()

brain_additions = """
        # 🔐 SECURITE & DONNEES
        self._register(Skill(
            "lire_presse_papier", ["presse papier", "lire presse papier", "clipboard"], 
            [r"lire.*presse.*papier", r"clipboard"], skills.lire_presse_papier, "Lire Presse-Papier", "Sécurité"
        ))
        self._register(Skill(
            "ecrire_presse_papier", ["copier", "mettre dans presse papier"], 
            [r"copier\s+[\"']?(.+?)[\"']?$"], skills.ecrire_presse_papier, "Copier Texte", "Sécurité"
        ))
        self._register(Skill(
            "generer_mot_de_passe", ["mot de passe", "password", "generer mdp"], 
            [r"(?:generer|creer).*mot.*passe(?:\s+(\d+))?", r"mdp(?:\s+(\d+))?"], skills.generer_mot_de_passe, "Générer MDP", "Sécurité"
        ))
        self._register(Skill(
            "hash_fichier", ["hash", "md5", "sha256"], 
            [r"hash\s+(md5|sha1|sha256|sha512)\s+(?:de\s+)?(.+)"], skills.hash_fichier, "Hash Fichier", "Sécurité"
        ))
        self._register(Skill(
            "lister_ports_ouverts", ["ports", "netstat", "ports ouverts"], 
            [r"ports"], skills.lister_ports_ouverts, "Ports Ouverts", "Sécurité"
        ))
        self._register(Skill(
            "vider_cache_dns", ["vider dns", "flush dns", "cache dns"], 
            [r"vider.*dns", r"flush.*dns"], skills.vider_cache_dns, "Vider DNS", "Sécurité"
        ))

        # 🔧 UTILITAIRES
"""
if "lire_presse_papier" not in brain_content:
    brain_content = brain_content.replace("# 🔧 UTILITAIRES", brain_additions.strip())

with open(brain_path, "w", encoding="utf-8") as f:
    f.write(brain_content)

print("MAJ OK")
