from flask import Blueprint, render_template, abort
import dyrepensjonat_repo as repo

bp = Blueprint("stays", __name__)


@bp.route("/alle-opphold")
def stays_list():
    stays = repo.get_all_stays()
    return render_template("stays.html", stays=stays)


@bp.route("/opphold/<int:stay_id>")
def stay_detail(stay_id):
    stay = repo.get_stay(stay_id)
    if stay is None:
        abort(404)
    return render_template("stay.html", stay=stay)