from pathlib import Path

from flask import send_from_directory
from flask_restx import Resource

from backend.app.api import api
from backend.game.manifest import ManifestError
from backend.game.public import public_manifest
from backend.game.service import get_game

game_ns = api.namespace('game', description='Game manifest and assets')


@game_ns.route("")
class GameManifest(Resource):
    def get(self):
        # public runtime configuration.
        try:
            manifest = get_game()
        except ManifestError as exc:
            game_ns.logger.error("Invalid game manifest: %s", exc)
            return {
                "error": "invalid game manifest",
                "details": exc.errors,
            }, 503

        return public_manifest(manifest), 200, {
            "Cache-Control": "public, max-age=60",
        }


@game_ns.route("/gui/<path:filename>")
class GameGui(Resource):
    def get(self, filename):
        # serve only game/gui; send_from_directory blocks traversal.
        try:
            gui_dir = Path(get_game().root) / "gui"
        except ManifestError:
            return "Game GUI unavailable", 503

        response = send_from_directory(
            str(gui_dir), filename, conditional=True)
        response.headers["Cache-Control"] = "public, max-age=3600"
        return response
