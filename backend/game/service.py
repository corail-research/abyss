"""
Cached access to the active game manifest.
"""

from functools import lru_cache

from backend.config import Config
from backend.game.manifest import GameManifest, load_manifest


@lru_cache(maxsize=1)
def get_game() -> GameManifest:
    # one load per worker; clear the cache in tests if needed.
    return load_manifest(Config.GAME_DIR)
