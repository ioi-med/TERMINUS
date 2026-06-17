"""
TERMINUS — Module Cerveau (Brain)
Parseur de langage naturel léger et routeur de commandes.
"""

import re
import unicodedata
from dataclasses import dataclass
from typing import Callable, List, Tuple, Any

from core import skills


@dataclass
class Skill:
    name: str
    keywords: List[str]
    patterns: List[str]
    handler: Callable
    description: str
    category: str
    dangerous: bool = False


class Brain:
    def __init__(self):
        self.skills = []
        self.history = []
        self._register_all_skills()

    def _normalize(self, text: str) -> str:
        """Normaliser le texte : minuscules, sans accents."""
        text = text.lower()
        text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
        return text

    def _register_all_skills(self):
        """Enregistrer toutes les compétences disponibles."""
        # 📁 FICHIERS & DOSSIERS
        self._register(Skill(
            "creer_fichier", ["creer fichier", "nouveau fichier", "touch"], 
            [r"creer.*fichier\s+(.+)"], skills.creer_fichier, "Créer un fichier", "Fichiers"
        ))
        self._register(Skill(
            "creer_dossier", ["creer dossier", "nouveau dossier", "mkdir"], 
            [r"creer.*dossier\s+(.+)"], skills.creer_dossier, "Créer un dossier", "Fichiers"
        ))
        self._register(Skill(
            "supprimer", ["supprimer", "effacer", "delete", "rm"], 
            [r"supprimer\s+(?!note\b)(.+)"], skills.supprimer, "Supprimer fichier/dossier", "Fichiers", dangerous=True
        ))
        self._register(Skill(
            "renommer", ["renommer", "mv"], 
            [r"renommer\s+(.+?)\s+(?:en|vers)\s+(.+)"], skills.renommer, "Renommer", "Fichiers"
        ))
        self._register(Skill(
            "lister_dossier", ["lister", "ls", "contenu"], 
            [r"lister\s+(.+)"], skills.lister_dossier, "Lister dossier", "Fichiers"
        ))
        self._register(Skill(
            "rechercher_fichier", ["rechercher fichier", "trouver fichier"], 
            [r"rechercher.*fichier\s+(.+?)(?:\s+dans\s+(.+))?$"], skills.rechercher_fichier, "Rechercher fichier", "Fichiers"
        ))
        self._register(Skill(
            "copier_fichier", ["copier", "cp"], 
            [r"copier\s+(.+?)\s+(?:vers|dans)\s+(.+)"], skills.copier_fichier, "Copier", "Fichiers"
        ))
        self._register(Skill(
            "deplacer_fichier", ["deplacer", "bouger"], 
            [r"deplacer\s+(.+?)\s+(?:vers|dans)\s+(.+)"], skills.deplacer_fichier, "Déplacer", "Fichiers"
        ))
        self._register(Skill(
            "lire_fichier", ["lire", "afficher fichier", "cat"], 
            [r"lire\s+(?!presse.*papier)(.+)"], skills.lire_fichier, "Lire fichier", "Fichiers"
        ))
        self._register(Skill(
            "ecrire_fichier", ["ecrire", "ajouter texte"], 
            [r"ecrire\s+[\"']?(.+?)[\"']?\s+dans\s+(.+)"], lambda contenu, chemin: skills.ecrire_fichier(chemin, contenu), "Écrire fichier", "Fichiers"
        ))
        self._register(Skill(
            "arborescence", ["arborescence", "tree"], 
            [r"arborescence(?:\s+(.+))?"], skills.arborescence, "Arborescence", "Fichiers"
        ))
        self._register(Skill(
            "taille_dossier", ["taille dossier", "taille de"], 
            [r"taille.*dossier\s+(.+)"], skills.taille_dossier, "Taille dossier", "Fichiers"
        ))
        self._register(Skill(
            "rechercher_texte", ["rechercher texte", "grep", "chercher texte"], 
            [r"rechercher.*texte\s+[\"']?(.+?)[\"']?\s+dans\s+(.+)", r"rechercher.*texte\s+(.+)"], skills.rechercher_texte, "Chercher texte", "Fichiers"
        ))

        # 📦 COMPRESSION
        self._register(Skill(
            "compresser", ["compresser", "zip"], 
            [r"^compresser\s+(.+)"], skills.compresser, "Compresser", "Compression"
        ))
        self._register(Skill(
            "decompresser", ["decompresser", "extraire", "unzip"], 
            [r"decompresser\s+(.+)"], skills.decompresser, "Décompresser", "Compression"
        ))

        # 🚀 APPLICATIONS
        self._register(Skill(
            "ouvrir_application", ["ouvrir", "lancer", "demarrer"], 
            [r"(?:ouvrir|lancer|demarrer)\s+(?!site\b)(.+)"], skills.ouvrir_application, "Ouvrir App", "Applications"
        ))
        self._register(Skill(
            "fermer_application", ["fermer", "quitter", "kill"], 
            [r"(?:fermer|quitter)\s+(.+)"], skills.fermer_application, "Fermer App", "Applications"
        ))
        self._register(Skill(
            "lister_processus", ["processus", "taches", "taskmgr", "ps"], 
            [r"processus(?:\s+(.+))?"], skills.lister_processus, "Lister Processus", "Applications"
        ))
        self._register(Skill(
            "tuer_processus", ["tuer", "forcer fermeture"], 
            [r"(?:tuer|forcer.*fermeture)\s+(.+)"], skills.tuer_processus, "Tuer Processus", "Applications", dangerous=True
        ))

        # 💻 SYSTEME
        self._register(Skill(
            "info_systeme", ["systeme", "info systeme", "configuration", "specs"], 
            [r"info.*systeme"], skills.info_systeme, "Info Système", "Système"
        ))
        self._register(Skill(
            "usage_disque", ["disques", "stockage", "espace disque"], 
            [r"disques?"], skills.usage_disque, "Usage Disque", "Système"
        ))
        self._register(Skill(
            "capture_ecran", ["capture", "screenshot", "imprecran"], 
            [r"capture(?:\s+(.+))?"], skills.capture_ecran, "Capture d'écran", "Système"
        ))
        self._register(Skill(
            "verrouiller_pc", ["verrouiller", "lock"], 
            [r"verrouiller"], skills.verrouiller_pc, "Verrouiller", "Système"
        ))
        self._register(Skill(
            "eteindre_pc", ["eteindre", "arreter", "shutdown"], 
            [r"eteindre(?:\s+dans\s+(\d+))?"], skills.eteindre_pc, "Éteindre", "Système", dangerous=True
        ))
        self._register(Skill(
            "redemarrer_pc", ["redemarrer", "reboot"], 
            [r"redemarrer(?:\s+dans\s+(\d+))?"], skills.redemarrer_pc, "Redémarrer", "Système", dangerous=True
        ))
        self._register(Skill(
            "annuler_extinction", ["annuler extinction", "annuler redemarrage"], 
            [r"annuler.*(extinction|redemarrage)"], skills.annuler_extinction, "Annuler Extinction", "Système"
        ))
        self._register(Skill(
            "mettre_en_veille", ["veille", "suspend"], 
            [r"veille"], skills.mettre_en_veille, "Veille", "Système"
        ))
        self._register(Skill(
            "regler_volume", ["volume", "son", "mute", "muet"], 
            [r"volume\s+(mute|muet|up|plus|down|moins|baisser|augmenter)", r"(mute|muet)"], skills.regler_volume, "Volume", "Système"
        ))
        self._register(Skill(
            "changer_fond_ecran", ["fond ecran", "wallpaper"], 
            [r"fond.*ecran\s+(.+)"], skills.changer_fond_ecran, "Fond d'écran", "Système"
        ))
        self._register(Skill(
            "vider_corbeille", ["vider corbeille", "corbeille"], 
            [r"vider.*corbeille"], skills.vider_corbeille, "Vider Corbeille", "Système", dangerous=True
        ))

        # 🌐 RESEAU
        self._register(Skill(
            "adresse_ip", ["ip", "adresse ip", "mon ip"], 
            [r"ip"], skills.adresse_ip, "Adresses IP", "Réseau"
        ))
        self._register(Skill(
            "ping", ["ping", "tester connexion"], 
            [r"ping\s+(.+)"], skills.ping, "Ping", "Réseau"
        ))
        self._register(Skill(
            "info_wifi", ["wifi", "reseau sans fil"], 
            [r"wifi"], skills.info_wifi, "Info WiFi", "Réseau"
        ))
        self._register(Skill(
            "ouvrir_site", ["ouvrir site", "aller sur"], 
            [r"ouvrir.*site\s+(.+)"], skills.ouvrir_site, "Ouvrir Site", "Réseau"
        ))

        # 🔐 SECURITE & DONNEES
        self._register(Skill(
            "lire_presse_papier", ["presse papier", "lire presse papier", "clipboard"], 
            [r"lire.*presse.*papier", r"clipboard"], skills.lire_presse_papier, "Lire Presse-Papier", "Sécurité"
        ))
        self._register(Skill(
            "ecrire_presse_papier", ["copier", "mettre dans presse papier"], 
            [r'copier\s+["\']?(.+?)["\']?$'], skills.ecrire_presse_papier, "Copier Texte", "Sécurité"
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
            [r"^ports$"], skills.lister_ports_ouverts, "Ports Ouverts", "Sécurité"
        ))
        self._register(Skill(
            "vider_cache_dns", ["vider dns", "flush dns", "cache dns"], 
            [r"vider.*dns", r"flush.*dns"], skills.vider_cache_dns, "Vider DNS", "Sécurité"
        ))

        
        self._register(Skill(
            "generer_uuid", ["generer uuid", "creer uuid", "uuid"], 
            [r"^(?:generer\s+|creer\s+)?uuid$"], skills.generer_uuid, "Générer UUID", "Sécurité"
        ))
        self._register(Skill(
            "encoder_base64", ["encoder base64", "base64 encode"], 
            [r"encoder.*base64\s+(.+)"], skills.encoder_base64, "Encoder Base64", "Sécurité"
        ))
        self._register(Skill(
            "decoder_base64", ["decoder base64", "base64 decode"], 
            [r"decoder.*base64\s+(.+)"], skills.decoder_base64, "Décoder Base64", "Sécurité"
        ))
        self._register(Skill(
            "url_encode", ["url encode", "encoder url"], 
            [r"url.*encode\s+(.+)", r"encoder.*url\s+(.+)"], skills.url_encode, "URL Encode", "Sécurité"
        ))
        self._register(Skill(
            "url_decode", ["url decode", "decoder url"], 
            [r"url.*decode\s+(.+)", r"decoder.*url\s+(.+)"], skills.url_decode, "URL Decode", "Sécurité"
        ))
        self._register(Skill(
            "lister_variables_environnement", ["variables environnement", "env"], 
            [r"variables?.*environnement", r"^env$"], skills.lister_variables_environnement, "Variables d'environnement", "Système"
        ))
        self._register(Skill(
            "vider_presse_papier", ["vider presse papier", "effacer presse papier", "clear clipboard"], 
            [r"vider.*presse.*papier", r"effacer.*presse.*papier"], skills.vider_presse_papier, "Vider Presse-Papier", "Sécurité"
        ))
        self._register(Skill(
            "info_cpu", ["info cpu", "cpu", "processeur"], 
            [r"info.*cpu", r"^cpu$", r"^processeur$"], skills.info_cpu, "Info CPU", "Système"
        ))
        self._register(Skill(
            "uptime", ["uptime", "temps de fonctionnement", "allume depuis"], 
            [r"^uptime$", r"temps.*fonctionnement", r"allume.*depuis"], skills.uptime, "Uptime", "Système"
        ))
        self._register(Skill(
            "lister_utilisateurs", ["utilisateurs", "lister utilisateurs", "users"], 
            [r"^(?:lister\s+)?utilisateurs$", r"^users$"], skills.lister_utilisateurs, "Lister Utilisateurs", "Système"
        ))

        # 🎁 NOUVEAUTES
        self._register(Skill(
            "meteo", ["meteo", "temps", "weather"], 
            [r"^meteo(?:\s+(?:a|pour|de)\s+)?(.+)?$"], skills.meteo, "Météo", "Utilitaires"
        ))
        self._register(Skill(
            "ip_publique", ["ip publique", "mon ip internet"], 
            [r"^ip\s+publique$"], skills.ip_publique, "IP Publique", "Réseau"
        ))
        self._register(Skill(
            "generer_qrcode", ["qrcode", "code qr", "qr code"], 
            [r"qr(?:code)?(?:\s+(.+))?"], skills.generer_qrcode, "Générer QR Code", "Utilitaires"
        ))
        self._register(Skill(
            "raccourcir_url", ["raccourcir", "tinyurl", "shorten"], 
            [r"raccourcir(?:\s+url)?\s+(.+)"], skills.raccourcir_url, "Raccourcir URL", "Utilitaires"
        ))
        self._register(Skill(
            "text_to_speech", ["lire texte", "parler", "voix"], 
            [r"(?:lire|parler|prononcer)\s+(.+)"], skills.text_to_speech, "Lire Texte", "Utilitaires"
        ))
        self._register(Skill(
            "telecharger", ["telecharger", "download"], 
            [r"telecharger\s+(.+)"], skills.telecharger, "Télécharger", "Réseau"
        ))
        self._register(Skill(
            "vider_temp", ["vider temp", "nettoyer pc"], 
            [r"vider\s+temp", r"nettoyer\s+pc"], skills.vider_temp, "Vider Temp", "Système"
        ))
        self._register(Skill(
            "tirage_au_sort", ["tirer", "tirage", "choisir au hasard"], 
            [r"tirage.*sort\s+(.+)", r"choisir\s+(.+)"], skills.tirage_au_sort, "Tirage au sort", "Utilitaires"
        ))
        self._register(Skill(
            "blague", ["blague", "raconter blague", "joke"], 
            [r"^blague$"], skills.blague, "Blague", "Utilitaires"
        ))
        self._register(Skill(
            "lancer_des", ["lancer de", "des", "dice"], 
            [r"lancer\s+(\d+)?\s*d[eé]s?(?:\s+(?:a|de)\s+(\d+)\s+faces?)?", r"^d[eé]s?$"], skills.lancer_des, "Lancer des dés", "Utilitaires"
        ))

        # 🔧 UTILITAIRES
        self._register(Skill(
            "date_heure", ["date", "heure", "quel jour", "quelle heure"], 
            [r"^(?:date|heure)$"], skills.date_heure, "Date/Heure", "Utilitaires"
        ))
        self._register(Skill(
            "calculer", ["calculer", "combien font", "math"], 
            [r"calculer\s+(.+)"], skills.calculer, "Calculatrice", "Utilitaires"
        ))
        self._register(Skill(
            "ajouter_note", ["noter", "prendre note", "ajouter note"], 
            [r"noter\s+(.+)"], skills.ajouter_note, "Ajouter Note", "Utilitaires"
        ))
        self._register(Skill(
            "lister_notes", ["notes", "mes notes", "lire notes"], 
            [r"^notes$"], skills.lister_notes, "Lister Notes", "Utilitaires"
        ))
        self._register(Skill(
            "supprimer_note", ["supprimer note"], 
            [r"supprimer.*note\s+(\d+)"], skills.supprimer_note, "Supprimer Note", "Utilitaires"
        ))
        self._register(Skill(
            "programmer_rappel", ["rappel", "rappelle moi"], 
            [r"^rappel\s+[\"']?(.+?)[\"']?\s+dans\s+(\d+)"], skills.programmer_rappel, "Rappel", "Utilitaires"
        ))
        self._register(Skill(
            "aide", ["aide", "help", "commandes"], 
            [r"^(?:aide|help)$"], skills.aide, "Aide", "Utilitaires"
        ))
        self._register(Skill(
            "executer_commande", ["cmd", "shell", "powershell", "executer"], 
            [r"(?:cmd|shell|executer)\s+(.+)"], skills.executer_commande, "Exécuter Cmd", "Utilitaires", dangerous=True
        ))

    def _register(self, skill: Skill):
        self.skills.append(skill)

    def skill_count(self) -> int:
        return len(self.skills)

    def parse(self, user_input: str) -> Tuple[Skill, Tuple, float]:
        """Analyse l'entrée et retourne la meilleure compétence, ses arguments, et le score."""
        norm_input = self._normalize(user_input).strip()
        best_skill = None
        best_args = ()
        best_score = 0.0

        for skill in self.skills:
            score = 0.0
            args = ()

            # 1. Vérifier les Regex patterns
            for pattern in skill.patterns:
                match = re.search(pattern, norm_input)
                if match:
                    score = 1.0  # Match parfait via regex
                    args = match.groups()
                    break
            
            # 2. Vérifier les Mots-clés (fallback basique)
            if score == 0.0:
                for kw in skill.keywords:
                    if kw in norm_input:
                        score = 0.5
                        # Extraction naïve d'arguments si ce n'est pas un match regex
                        parts = user_input.split(kw, 1)
                        if len(parts) > 1 and parts[1].strip():
                            args = (parts[1].strip(),)
                        break

            if score > best_score:
                best_score = score
                best_skill = skill
                best_args = args

            if best_score == 1.0:
                break # On a trouvé le meilleur

        return best_skill, best_args, best_score

    def execute(self, user_input: str) -> dict:
        """Parse et exécute la commande."""
        self.history.append(user_input)
        
        # Gestion des commandes directes sans verbe (ex: url, math)
        if re.match(r"^[0-9\+\-\*\/\(\)\.\s]+$", user_input) and any(c.isdigit() for c in user_input):
             return skills.calculer(user_input)
             
        skill, args, score = self.parse(user_input)

        if not skill or score < 0.3:
            return {
                "success": False,
                "message": "❌ Je n'ai pas compris cette commande. Tape 'aide' pour voir ce que je peux faire."
            }

        # Nettoyage des arguments
        clean_args = []
        for arg in args:
            if isinstance(arg, str):
                arg = arg.strip(' "\'')
            if arg: # Ignorer les Nones
                clean_args.append(arg)

        if skill.dangerous:
            # On retourne une demande de confirmation au lieu d'exécuter directement
            return {
                "success": True,
                "_confirm": f"⚠️ Action sensible : {skill.description}. Veux-tu continuer ?",
                "_action": lambda: skill.handler(*clean_args)
            }

        try:
            return skill.handler(*clean_args)
        except TypeError as e:
            # Problème d'arguments
            return {"success": False, "message": f"❌ Arguments manquants ou invalides pour '{skill.name}'."}
        except Exception as e:
            return {"success": False, "message": f"❌ Erreur lors de l'exécution : {e}"}
