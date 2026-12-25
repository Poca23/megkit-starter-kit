"""Prompt for optional service commands before generating terminal files."""

from app.features.tasks import SERVICES


def collect_services(config, confirm):
    for name in SERVICES:
        current = config["commands"].get(name)
        if current:
            print(f"Commande actuelle pour {name} : {current}")
        try:
            value = confirm(f"Commande pour {name} (Entrée pour ignorer) : ").strip()
        except (EOFError, KeyboardInterrupt):
            print("Annulé : aucune écriture.")
            return False
        if value:
            config["commands"][name] = value
            if name not in config["terminals"]:
                config["terminals"].append(name)
            print(f"Commande à enregistrer pour {name} : {value}")
        elif current:
            print(f"Commande conservée pour {name} : {current}")
        else:
            config["commands"].pop(name, None)
            if name in config["terminals"]:
                config["terminals"].remove(name)
    if not config["commands"]:
        config.pop("commands")
    return True
