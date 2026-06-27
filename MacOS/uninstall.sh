#!/bin/zsh
# ═══════════════════════════════════════════════════════════
#  TERMINUS — Désinstallation pour macOS
# ═══════════════════════════════════════════════════════════

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

SCRIPT_DIR="${0:A:h}"

echo ""
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo "${CYAN}${BOLD}  Désinstallation de TERMINUS${NC}"
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo ""

# ─────────────────────────────────────────────────────────
# 1. Supprimer le lien symbolique
# ─────────────────────────────────────────────────────────
echo "${YELLOW}[1/3]${NC} Suppression de la commande 'tms'..."

if [[ -L "/usr/local/bin/tms" || -f "/usr/local/bin/tms" ]]; then
    sudo rm -f "/usr/local/bin/tms"
    echo "${GREEN}[OK]${NC} Commande 'tms' supprimée de /usr/local/bin/"
else
    echo "${YELLOW}[INFO]${NC} La commande 'tms' n'était pas installée dans /usr/local/bin/"
fi

# ─────────────────────────────────────────────────────────
# 2. Désinstaller les dépendances Python
# ─────────────────────────────────────────────────────────
echo ""
echo "${YELLOW}[2/3]${NC} Désinstallation des dépendances Python..."

if command -v python3 &> /dev/null; then
    python3 -m pip uninstall -r "$SCRIPT_DIR/requirements.txt" -y --quiet 2>/dev/null || true
    echo "${GREEN}[OK]${NC} Dépendances supprimées (Python est conservé)."
else
    echo "${YELLOW}[INFO]${NC} Python 3 non trouvé, pas de dépendances à supprimer."
fi

# ─────────────────────────────────────────────────────────
# 3. Supprimer les données persistantes et configurations
# ─────────────────────────────────────────────────────────
echo ""
echo "${YELLOW}[3/3]${NC} Nettoyage des données et configurations..."

# Notes
NOTES_FILE="$HOME/.terminus_notes.json"
if [[ -f "$NOTES_FILE" ]]; then
    rm -f "$NOTES_FILE"
    echo "${GREEN}[OK]${NC} Notes TERMINUS supprimées."
else
    echo "${YELLOW}[INFO]${NC} Pas de fichier de notes trouvé."
fi

# Démarrage automatique (LaunchAgent)
PLIST_FILE="$HOME/Library/LaunchAgents/com.terminus.agent.plist"
if [[ -f "$PLIST_FILE" ]]; then
    launchctl unload "$PLIST_FILE" 2>/dev/null || true
    rm -f "$PLIST_FILE"
    echo "${GREEN}[OK]${NC} Agent de démarrage automatique supprimé."
fi

# ─────────────────────────────────────────────────────────
# Demander si on supprime le dossier
# ─────────────────────────────────────────────────────────
echo ""
read "choice?Voulez-vous aussi supprimer le dossier TERMINUS ? (o/n) "
if [[ "$choice" == "o" || "$choice" == "O" || "$choice" == "oui" ]]; then
    PARENT_DIR="$(dirname "$SCRIPT_DIR")"
    echo "${YELLOW}[INFO]${NC} Suppression du dossier MacOS dans 3 secondes..."
    sleep 3
    rm -rf "$SCRIPT_DIR"
    echo "${GREEN}[OK]${NC} Dossier supprimé."
fi

echo ""
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo "${GREEN}${BOLD}  ✅ TERMINUS a été désinstallé.${NC}"
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo ""
