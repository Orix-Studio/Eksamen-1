from flask import Blueprint, render_template
import dyrepensjonat_repo as repo

bp = Blueprint("stays", __name__)


@bp.route("/stays")
def stays_list():
    stays = repo.get_all_stays()
    return render_template("stays.html", stays=stays)