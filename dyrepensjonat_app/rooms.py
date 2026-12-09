from flask import Blueprint, render_template, abort
import dyrepensjonat_repo as repo

bp = Blueprint("rooms", __name__)


@bp.route("/alle-rom")
def rooms_list():
    rooms = repo.get_all_rooms()
    return render_template("rooms.html", rooms = rooms)


@bp.route("/rom/<int:room_id>")
def room_detail(room_id):
    room = repo.get_room(room_id)
    if room is None:
        abort(404)
    return render_template("room.html", room = room)