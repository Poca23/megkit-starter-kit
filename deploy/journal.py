# Cœur MEGKit : ne pas modifier
from datetime import datetime
from pathlib import Path


def journaliser(echecs, fichier=None):
    """Ajoute le résultat des contrôles au journal local."""
    try:
        fichier = fichier or Path.home() / ".megkit" / "journal.log"
        fichier.parent.mkdir(parents=True, exist_ok=True)
        resultat = "ÉCHEC " + ", ".join(echecs) if echecs else "OK"
        date = datetime.now().isoformat(timespec="seconds")
        projet = Path(__file__).resolve().parent.parent.name
        with fichier.open("a", encoding="utf-8") as journal:
            journal.write(f"{date} {projet} {resultat}\n")
        print(f"Journal : {fichier}")
    except (OSError, RuntimeError) as erreur:
        print(f"AVIS : journal non écrit ({erreur}).")
