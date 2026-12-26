"""Confirm terminal file changes, preserve backups, and write generated files."""


def confirm_and_write(
    config_file,
    target,
    config_changed,
    tasks_changed,
    config_text,
    tasks_text,
    has_config,
    confirm,
    settings_target=None,
    settings_changed=False,
    settings_text=None,
):
    if not config_changed and not tasks_changed and not settings_changed:
        print("Les terminaux sont déjà à jour.")
        return 0
    written = [config_file] if config_changed else []
    written += [target] if tasks_changed else []
    written += [settings_target] if settings_changed else []
    backups = (
        [config_file.with_suffix(".json.bak")] if config_changed and has_config else []
    )
    if tasks_changed and target.exists():
        backups.append(target.with_suffix(".json.bak"))
    if settings_changed and settings_target.exists():
        backups.append(settings_target.with_suffix(".json.bak"))
    print("Fichiers qui seront écrits : " + ", ".join(map(str, written + backups)))
    try:
        answer = confirm("Confirmer ? (o/N) ")
    except (EOFError, KeyboardInterrupt):
        answer = ""
    if answer.strip().lower() != "o":
        print("Annulé : aucune écriture.")
        return 1
    if config_changed and has_config:
        backup = config_file.with_suffix(".json.bak")
        backup.write_text(config_file.read_text(encoding="utf-8"), encoding="utf-8")
    if tasks_changed and target.exists():
        backup = target.with_suffix(".json.bak")
        backup.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")
    if settings_changed and settings_target.exists():
        backup = settings_target.with_suffix(".json.bak")
        backup.write_text(settings_target.read_text(encoding="utf-8"), encoding="utf-8")
    if config_changed:
        config_file.write_text(config_text, encoding="utf-8")
    if tasks_changed:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(tasks_text, encoding="utf-8")
    if settings_changed:
        settings_target.parent.mkdir(parents=True, exist_ok=True)
        settings_target.write_text(settings_text, encoding="utf-8")
    print("Terminaux générés.")
    return 0
