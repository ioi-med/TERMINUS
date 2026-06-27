"""
TERMINUS — Module UI (Interface Utilisateur)
Interface terminal magnifique avec Rich.
"""

import time
import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.align import Align
from rich.prompt import Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn

class TerminusUI:
    def __init__(self):
        self.console = Console()
        self.theme_color = "cyan"
        self.gradient_colors = ["#00f2fe", "#4facfe", "#00c6ff", "#0072ff", "#3a7bd5"]

    def _gradient_text(self, text: str) -> Text:
        """Crée un texte avec un dégradé de couleurs."""
        rich_text = Text()
        color_len = len(self.gradient_colors)
        for i, char in enumerate(text):
            color = self.gradient_colors[i % color_len]
            rich_text.append(char, style=color)
        return rich_text

    def banner(self):
        """Affiche la bannière TERMINUS."""
        banner_ascii = """
████████╗███████╗██████╗ ███╗   ███╗██╗███╗   ██╗██╗   ██╗███████╗
╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║████╗  ██║██║   ██║██╔════╝
   ██║   █████╗  ██████╔╝██╔████╔██║██║██╔██╗ ██║██║   ██║███████╗
   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██║╚██╗██║██║   ██║╚════██║
   ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║ ╚████║╚██████╔╝███████║
   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚══════╝
        """
        
        panel = Panel(
            Align.center(self._gradient_text(banner_ascii) + Text("\nAgent IA Local • 35+ Compétences • Aucune API requise", style="italic #888888")),
            border_style=self.gradient_colors[0],
            padding=(1, 2)
        )
        self.console.print(panel)

    def startup_animation(self):
        """Affiche une animation de démarrage sympa."""
        self.console.clear()
        with Progress(
            SpinnerColumn(spinner_name="dots", style="cyan"),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=40, style="cyan", complete_style="green"),
            TimeRemainingColumn(),
            console=self.console,
            transient=True
        ) as progress:
            task1 = progress.add_task("[cyan]Initialisation du noyau...", total=100)
            task2 = progress.add_task("[blue]Chargement des compétences...", total=100)
            task3 = progress.add_task("[magenta]Démarrage des systèmes...", total=100)
            
            while not progress.finished:
                progress.update(task1, advance=4)
                if progress.tasks[task1].completed >= 30:
                    progress.update(task2, advance=3)
                if progress.tasks[task2].completed >= 50:
                    progress.update(task3, advance=5)
                time.sleep(0.02)
        
        self.console.clear()

    def print_welcome(self, skill_count: int):
        self.console.print(f"\n[green]✅ TERMINUS est en ligne.[/green] [dim]({skill_count} compétences chargées)[/dim]")
        self.console.print("[dim]Tape 'aide' pour voir ce que je peux faire. Tape 'quit' pour quitter.[/dim]\n")

    def print_goodbye(self):
        self.console.print("\n[bold cyan]TERMINUS[/bold cyan] [dim]s'éteint. À bientôt ! 👋[/dim]\n")

    def get_input(self) -> str:
        """Affiche le prompt et récupère l'entrée utilisateur."""
        try:
            return self.console.input(f"\n[bold {self.theme_color}]TERMINUS ❯[/bold {self.theme_color}] ").strip()
        except KeyboardInterrupt:
            raise

    def print_thinking(self):
        """Petite animation de réflexion."""
        # Pour une console interactive simple, on peut juste utiliser le spinner de rich si on voulait bloquer.
        # Ici on imprime juste un petit indicateur vite fait car l'exécution est très rapide en local.
        pass

    def print_error(self, message: str):
        self.console.print(Panel(message, style="bold red", border_style="red", title="[bold red]Erreur[/bold red]", title_align="left"))

    def print_warning(self, message: str):
        self.console.print(f"[bold yellow]{message}[/bold yellow]")

    def print_confirm(self, message: str) -> bool:
        """Demande une confirmation à l'utilisateur."""
        return Confirm.ask(f"[bold yellow]{message}[/bold yellow]")

    def print_result(self, result: dict):
        """Affiche le résultat de manière formatée selon son type de données."""
        if not result.get("success"):
            self.print_error(result.get("message", "Erreur inconnue"))
            return

        message = result.get("message", "")
        data = result.get("data")

        # Afficher le message de succès principal
        self.console.print(f"[bold green]{message}[/bold green]")

        if data is None:
            return

        # Rendu selon le type de données
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            # Liste de dictionnaires -> Table
            table = Table(show_header=True, header_style=f"bold {self.theme_color}", border_style="dim")
            # Ajouter les colonnes basées sur les clés du premier dict
            for key in data[0].keys():
                table.add_column(str(key).capitalize())
            
            # Ajouter les lignes
            for item in data:
                row = [str(val) for val in item.values()]
                table.add_row(*row)
            
            self.console.print(table)

        elif isinstance(data, dict):
            # Dictionnaire simple -> Table clé/valeur
            table = Table(show_header=False, border_style="dim")
            table.add_column("Clé", style=f"bold {self.theme_color}")
            table.add_column("Valeur")
            for k, v in data.items():
                table.add_row(str(k), str(v))
            self.console.print(table)

        elif isinstance(data, str):
            # Chaîne de caractères -> Panel
            # Vérifier si c'est de l'arborescence ou long texte
            if "\n" in data and len(data.split("\n")) > 3:
                self.console.print(Panel(data, border_style=self.theme_color, expand=False))
            else:
                self.console.print(data)

        elif isinstance(data, list):
            # Liste simple
            for item in data:
                self.console.print(f"• {item}")
        else:
            self.console.print(data)

    def print_help(self, help_data: dict):
        """Affiche l'aide de manière très visuelle avec des catégories."""
        self.console.print("\n")
        
        for category, commands in help_data.items():
            table = Table(show_header=False, border_style="dim", box=None, padding=(0, 2))
            table.add_column("Commande", style=f"bold {self.theme_color}", width=35)
            table.add_column("Description", style="white")
            
            for cmd, desc in commands:
                table.add_row(cmd, desc)
                
            panel = Panel(table, title=f"[bold white]{category}[/bold white]", title_align="left", border_style=self.theme_color)
            self.console.print(panel)
            self.console.print()
