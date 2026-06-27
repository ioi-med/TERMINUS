#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║  TERMINUS — Agent IA Local pour macOS                        ║
║  35+ compétences • Aucune clé API requise • 100% hors-ligne ║
╚══════════════════════════════════════════════════════════════╝

Point d'entrée principal de l'agent TERMINUS.
Lance l'interface terminal interactive et le moteur de commandes.
"""

import sys
import os
import signal

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.brain import Brain
from core.ui import TerminusUI


def main(initial_command=None):
    """Boucle principale de l'agent TERMINUS."""
    ui = TerminusUI()
    brain = Brain()

    # Animation de démarrage
    ui.startup_animation()
    ui.banner()

    # Message de bienvenue
    ui.print_welcome(brain.skill_count())

    # Exécuter la commande initiale si fournie
    if initial_command:
        ui.console.print(f"\n[cyan]❯ {initial_command}[/cyan]")
        ui.print_thinking()
        result = brain.execute(initial_command)
        if result.get("_confirm"):
            confirmed = ui.print_confirm(result["_confirm"])
            if confirmed:
                result = result["_action"]()
                ui.print_result(result)
            else:
                ui.print_warning("Action annulée.")
        elif result.get("data") and isinstance(result["data"], dict) and "_help" in result.get("message", ""):
            ui.print_help(result["data"])
        else:
            ui.print_result(result)

    while True:
        try:
            # Récupérer l'entrée utilisateur
            user_input = ui.get_input()

            # Ignorer les entrées vides
            if not user_input:
                continue

            # Commandes spéciales de sortie
            if user_input.lower() in ('quit', 'exit', 'quitter', 'sortir', 'q', 'bye', 'au revoir'):
                ui.print_goodbye()
                break

            # Commande d'effacement
            if user_input.lower() in ('cls', 'clear', 'effacer'):
                os.system('cls' if os.name == 'nt' else 'clear')
                ui.banner()
                continue

            # Afficher l'animation de réflexion
            ui.print_thinking()

            # Exécuter la commande via le cerveau
            result = brain.execute(user_input)

            # Afficher le résultat
            if result.get("_confirm"):
                # Action dangereuse — demander confirmation
                confirmed = ui.print_confirm(result["_confirm"])
                if confirmed:
                    result = result["_action"]()
                    ui.print_result(result)
                else:
                    ui.print_warning("Action annulée.")
            elif result.get("data") and isinstance(result["data"], dict) and "_help" in result.get("message", ""):
                ui.print_help(result["data"])
            else:
                ui.print_result(result)

        except KeyboardInterrupt:
            ui.console.print("\n")
            ui.print_warning("Ctrl+C détecté. Tape 'quit' pour quitter.")
            continue
        except EOFError:
            ui.print_goodbye()
            break
        except Exception as e:
            ui.print_error(f"Erreur inattendue : {e}")
            continue


if __name__ == "__main__":
    initial_cmd = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    main(initial_cmd)
