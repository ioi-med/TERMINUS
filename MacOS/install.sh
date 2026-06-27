#!/bin/zsh
# ═══════════════════════════════════════════════════════════
#  TERMINUS — Installation pour macOS
#  Compatible macOS Sonoma (14.x) et versions ultérieures
# ═══════════════════════════════════════════════════════════

set -e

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
echo "${CYAN}${BOLD}  Installation de TERMINUS — Agent IA Local pour macOS${NC}"
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo ""

# ─────────────────────────────────────────────────────────
# 1. Vérifier Python 3
# ─────────────────────────────────────────────────────────
echo "${YELLOW}[1/4]${NC} Vérification de Python 3..."

if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1)
    echo "${GREEN}[OK]${NC} $PYTHON_VERSION est installé."
else
    echo "${RED}[ERREUR]${NC} Python 3 n'est pas installé."
    echo ""
    echo "  Pour installer Python 3 sur macOS :"
    echo ""
    echo "  ${CYAN}Option 1 (recommandée) :${NC}"
    echo "    Installe les Command Line Tools d'Apple :"
    echo "    ${BOLD}xcode-select --install${NC}"
    echo ""
    echo "  ${CYAN}Option 2 :${NC}"
    echo "    Télécharge Python depuis https://www.python.org/downloads/"
    echo ""
    echo "  ${CYAN}Option 3 (si Homebrew est installé) :${NC}"
    echo "    ${BOLD}brew install python3${NC}"
    echo ""

    # Tenter d'installer via xcode-select
    read "choice?Voulez-vous installer les Command Line Tools maintenant ? (o/n) "
    if [[ "$choice" == "o" || "$choice" == "O" || "$choice" == "oui" ]]; then
        echo "${YELLOW}[INFO]${NC} Lancement de l'installation..."
        xcode-select --install 2>/dev/null || true
        echo ""
        echo "${YELLOW}[ATTENTION]${NC} Une fenêtre d'installation va apparaître."
        echo "  Une fois l'installation terminée, relancez ce script."
        exit 0
    else
        echo "${RED}[ERREUR]${NC} Python 3 est requis. Installation annulée."
        exit 1
    fi
fi

# ─────────────────────────────────────────────────────────
# 2. Installer pip si nécessaire
# ─────────────────────────────────────────────────────────
echo ""
echo "${YELLOW}[2/4]${NC} Vérification de pip..."

if python3 -m pip --version &> /dev/null; then
    echo "${GREEN}[OK]${NC} pip est disponible."
else
    echo "${YELLOW}[INFO]${NC} Installation de pip..."
    python3 -m ensurepip --upgrade 2>/dev/null || {
        echo "${RED}[ERREUR]${NC} Impossible d'installer pip automatiquement."
        echo "  Essayez : ${BOLD}python3 -m ensurepip --upgrade${NC}"
        exit 1
    }
    echo "${GREEN}[OK]${NC} pip installé."
fi

# ─────────────────────────────────────────────────────────
# 3. Installer les dépendances
# ─────────────────────────────────────────────────────────
echo ""
echo "${YELLOW}[3/4]${NC} Installation des dépendances (rich, psutil, Pillow)..."

MAX_RETRIES=3
RETRY_COUNT=0
SUCCESS=false

while [[ $RETRY_COUNT -lt $MAX_RETRIES ]]; do
    if python3 -m pip install -r "$SCRIPT_DIR/requirements.txt" --quiet 2>/dev/null; then
        SUCCESS=true
        break
    else
        RETRY_COUNT=$((RETRY_COUNT + 1))
        if [[ $RETRY_COUNT -lt $MAX_RETRIES ]]; then
            echo "${YELLOW}[ATTENTION]${NC} Échec. Nouvelle tentative dans 3 secondes... ($RETRY_COUNT/$MAX_RETRIES)"
            sleep 3
        fi
    fi
done

if $SUCCESS; then
    echo "${GREEN}[OK]${NC} Dépendances installées avec succès."
else
    echo "${RED}[ERREUR]${NC} L'installation des dépendances a échoué après $MAX_RETRIES tentatives."
    echo "  Vérifiez votre connexion internet et réessayez."
    exit 1
fi

# ─────────────────────────────────────────────────────────
# 4. Installer la commande tms
# ─────────────────────────────────────────────────────────
echo ""
echo "${YELLOW}[4/4]${NC} Configuration de la commande 'tms'..."

# Rendre le script tms exécutable
chmod +x "$SCRIPT_DIR/tms"

# Déterminer le répertoire pour le lien symbolique
BIN_DIR="/usr/local/bin"

# Créer /usr/local/bin si nécessaire
if [[ ! -d "$BIN_DIR" ]]; then
    echo "${YELLOW}[INFO]${NC} Création de $BIN_DIR (nécessite le mot de passe administrateur)..."
    sudo mkdir -p "$BIN_DIR"
    sudo chown $(whoami) "$BIN_DIR"
fi

# Créer le lien symbolique
if [[ -L "$BIN_DIR/tms" || -f "$BIN_DIR/tms" ]]; then
    echo "${YELLOW}[INFO]${NC} Un ancien lien 'tms' existe déjà, mise à jour..."
    sudo rm -f "$BIN_DIR/tms"
fi

sudo ln -sf "$SCRIPT_DIR/tms" "$BIN_DIR/tms"

if [[ -L "$BIN_DIR/tms" ]]; then
    echo "${GREEN}[OK]${NC} Commande 'tms' installée dans $BIN_DIR/"
else
    echo "${YELLOW}[ATTENTION]${NC} Impossible de créer le lien dans $BIN_DIR."
    echo "  Ajoutez manuellement ce dossier à votre PATH :"
    echo "  ${BOLD}export PATH=\"$SCRIPT_DIR:\$PATH\"${NC}"
    echo "  (Ajoutez cette ligne à ~/.zshrc pour le rendre permanent)"
fi

# ─────────────────────────────────────────────────────────
# 5. Démarrage automatique (Optionnel)
# ─────────────────────────────────────────────────────────
echo ""
echo "${YELLOW}[5/5]${NC} Démarrage automatique..."
read "autostart?Voulez-vous lancer TERMINUS automatiquement au démarrage du Mac ? (o/n) "
if [[ "$autostart" == "o" || "$autostart" == "O" || "$autostart" == "oui" ]]; then
    PLIST_DIR="$HOME/Library/LaunchAgents"
    PLIST_FILE="$PLIST_DIR/com.terminus.agent.plist"
    
    mkdir -p "$PLIST_DIR"
    
    cat <<EOF > "$PLIST_FILE"
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.terminus.agent</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/zsh</string>
        <string>-c</string>
        <string>sleep 10 && /usr/local/bin/tms</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
EOF
    
    # Load the agent
    launchctl load "$PLIST_FILE" 2>/dev/null || true
    echo "${GREEN}[OK]${NC} TERMINUS se lancera au démarrage."
else
    echo "${YELLOW}[INFO]${NC} Démarrage automatique ignoré."
fi

# ─────────────────────────────────────────────────────────
# Terminé !
# ─────────────────────────────────────────────────────────
echo ""
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo "${GREEN}${BOLD}  ✅ TERMINUS est installé avec succès !${NC}"
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo ""
echo "  Tapez ${BOLD}tms${NC} dans n'importe quel terminal pour lancer l'agent."
echo ""
echo "  Exemples :"
echo "    ${CYAN}tms${NC}                    — Lancer TERMINUS en mode interactif"
echo "    ${CYAN}tms aide${NC}               — Voir toutes les commandes"
echo "    ${CYAN}tms système${NC}            — Informations système macOS"
echo "    ${CYAN}tms ouvrir safari${NC}      — Ouvrir Safari"
echo ""
echo "${CYAN}${BOLD}═══════════════════════════════════════════════════════════${NC}"
echo ""
