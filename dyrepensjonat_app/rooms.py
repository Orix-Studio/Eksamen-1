from flask import Blueprint, render_template, abort, flash, redirect, url_for, request
import dyrepensjonat_repo as repo
from .validation import validate_room_number_change, validate_room_type_change, validate_daily_rate_change, validate_new_room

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



@bp.route("/rom/ny", methods=["POST"])
def create_new_room():
    room_number = request.form.get("room_number")
    room_type = request.form.get("room_type")
    daily_rate = request.form.get("daily_rate")

    error = validate_new_room(request.form)
    if error:
        flash(error, "error")
        rooms = repo.get_all_rooms()
        return render_template("rooms.html", rooms=rooms, form=request.form)
    try:
        repo.add_new_room(
            room_number,
            room_type,
            daily_rate
        )
    except repo.DuplicateRoomInfo:
        flash("Dette romnummeret er allerede i bruk.", "error")
        rooms = repo.get_all_rooms()

        return render_template(
            "rooms.html",
            rooms=rooms,
            form=request.form
        )

    flash("Rommet ble opprettet.", "success")
    return redirect(url_for("rooms.rooms_list"))




@bp.route("/rom/<int:room_id>/endre-nummer", methods=["POST"])
def edit_room_number(room_id):
    room = repo.get_room(room_id)
    if room is None:
        abort(404)

    error, warning = validate_room_number_change(request.form, room["room_number"])
    room_number = request.form.get("room_number")
    if not error and not warning:
        try:
            repo.edit_room_number(
                room_id,
                room_number
            )
        except repo.NotFound:
            flash("Kunne ikke finne gjeldende rom i databasen.", "error")
        except repo.DuplicateRoomInfo:
            flash("Dette romnummeret er allerede i bruk.", "error")
        else:
            flash("Romnummeret er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("rooms.room_detail", room_id=room_id))



@bp.route("/rom/<int:room_id>/endre-type", methods=["POST"])
def edit_room_type(room_id):
    room = repo.get_room(room_id)
    if room is None:
        abort(404)

    error, warning = validate_room_type_change(request.form, room["room_type"])
    room_type = request.form.get("room_type")
    if not error and not warning:
        try:
            repo.edit_room_type(
                room_id,
                room_type
            )
        except repo.NotFound:
            flash("Kunne ikke finne gjeldende rom i databasen.", "error")
        else:
            flash("Romtype er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("rooms.room_detail", room_id=room_id))



@bp.route("/rom/<int:room_id>/endre-pris", methods=["POST"])
def edit_room_price(room_id):
    room = repo.get_room(room_id)
    if room is None:
        abort(404)

    error, warning = validate_daily_rate_change(request.form, room["daily_rate"])
    daily_rate = request.form.get("daily_rate")
    if not error and not warning:
        try:
            repo.edit_room_price(
                room_id,
                daily_rate
            )
        except repo.NotFound:
            flash("Kunne ikke finne gjeldende rom i databasen.", "error")
        else:
            flash("Prisen er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("rooms.room_detail", room_id=room_id))