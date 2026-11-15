import shutil
from pathlib import Path
from os.path import dirname, join

from flask_frozen import Freezer

from backend.models import Fight
from backend.models.enums import FightStatus

from backend.app import create_app

# Encapsulate the app inside the URL freezer
app = create_app(
        freeze=True, freeze_dest=join(dirname(__file__), "public", "api"))
freezer = Freezer(app, with_no_argument_rules=False, log_url_for=False)


# Filter for specific routes (offline)
@freezer.register_generator
def game_generator():
    # Frozen-Flask writes /game under public/api/game; renamed below.
    yield "/game"


@freezer.register_generator
def fights_generator():
    for status in FightStatus:
        yield f'/fights/{status._value_}/count.json'
        with open(
                join(app.config["FREEZER_DESTINATION"],
                     "fights", status._value_, "count.json")) as f:
            count = int(f.read())

        limit = 20
        for i in range(0, count, limit):
            page = (i // limit) + 1
            yield f'/fights/{status._value_}/{limit}/{page}/index.json'

        if status == FightStatus.DONE:
            for fight in Fight.query.all():
                yield f'/fights/json/{fight.id}/index.json'


@freezer.register_generator
def groups_generator():
    yield "/groups/agents_min_stats.json"
    yield "/groups/levd.json"
    yield "/groups/palmares.json"


if __name__ == '__main__':
    freezer.freeze()

    # route is /game, but the frozen frontend fetch /api/game.json.
    destination = Path(app.config["FREEZER_DESTINATION"])
    frozen_game = destination / "game"
    if frozen_game.is_file():
        frozen_game.replace(destination / "game.json")

    # GUI/rules/stats are static files, not API URLs.
    shutil.copytree(
        Path(app.config["GAME_DIR"]) / "gui",
        Path(app.config["FREEZER_DESTINATION"]).parent / "game" / "gui",
        dirs_exist_ok=True,
    )
