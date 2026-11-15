"""
Build the public game manifest exposed to the frontend.
"""

from pathlib import Path

from backend.game.manifest import GameManifest


def _gui_url(manifest: GameManifest, path: Path) -> str:
    # All public assets live under {manifest.root}/gui/.
    gui_root = (manifest.root / "gui").resolve()
    relative = path.resolve().relative_to(gui_root).as_posix()
    return f"/game/gui/{relative}"


def public_manifest(manifest: GameManifest) -> dict:
    # only presentation fields; no filesystem paths.
    rules = None
    if manifest.rules_download or manifest.rules_pages:
        rules = {}
        if manifest.rules_download:
            rules["download"] = {
                lang: _gui_url(manifest, path)
                for lang, path in manifest.rules_download.items()
            }
        if manifest.rules_pages:
            rules["pages"] = {
                lang: [_gui_url(manifest, path) for path in paths]
                for lang, paths in manifest.rules_pages.items()
            }

    stats = []
    for stat in manifest.stats:
        stats.append({
            "key": stat.key,
            "title": stat.title,
            "description": stat.description,
            "type": stat.type,
            "aggregation": stat.aggregation,
            "to_maximize": stat.to_maximize,
            "in_palmares": stat.in_palmares,
            "palmares_image": (
                _gui_url(manifest, stat.palmares_image)
                if stat.palmares_image is not None else None
            ),
        })

    return {
        "id": manifest.id,
        "version": manifest.version,
        "name": manifest.name,
        "description": manifest.description,
        "copyright": manifest.copyright,
        "players": manifest.players,
        "draws": manifest.draws,
        "gui": {"entry": _gui_url(manifest, manifest.gui_entry)},
        "rules": rules,
        "stats": stats,
    }
