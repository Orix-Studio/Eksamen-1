from flask import Blueprint, render_template, abort
import dyrepensjonat_repo as repo

bp = Blueprint("owners", __name__)


@bp.route("/alle-eiere")
def owners_list():
    owners = repo.get_all_owners()
    return render_template("owners.html", owners = owners)


@bp.route("/eier/<int:owner_id>")
def owner_detail(owner_id):
    owner = repo.get_owner(owner_id)
    if owner is None:
        abort(404)
    return render_template("owner.html", owner = owner)