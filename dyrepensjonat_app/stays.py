from flask import Blueprint, render_template, abort, flash, request, url_for, redirect
import dyrepensjonat_repo as repo
from.validation import validate_stay, validate_date_change, validate_pet_change, validate_room_change, validate_new_stay

bp = Blueprint("stays", __name__)



@bp.route("/alle-opphold")
def stays_list():
    stays = repo.get_all_stays()
    pets = repo.get_all_pets()
    rooms = repo.get_all_rooms()
    return render_template("stays.html", stays=stays, pets=pets, rooms=rooms)



@bp.route("/opphold/<int:stay_id>", methods=["GET", "POST"])
def stay_detail(stay_id):
    stay = repo.get_stay(stay_id)
    pets = repo.get_all_pets()
    rooms = repo.get_all_rooms()
    if stay is None:
        abort(404)
    return render_template("stay.html", stay=stay, pets=pets, rooms=rooms)



@bp.route("/opphold/nytt", methods=["POST"])
def create_new_stay():
    stays = repo.get_all_stays()
    pets = repo.get_all_pets()
    rooms = repo.get_all_rooms()

    pet_id = request.form.get("pet_id")
    room_id = request.form.get("room_id")
    check_in = request.form.get("check_in")
    check_out = request.form.get("check_out")

    error = validate_new_stay(request.form)
    if error:
        flash(error, "error")
        stays = repo.get_all_stays()
        pets = repo.get_all_pets()
        rooms = repo.get_all_rooms()
        return render_template("stays.html", stays=stays, pets=pets, rooms=rooms, form=request.form)
    try:
        repo.add_new_stay(
            pet_id,
            room_id,
            check_in,
            check_out
        )
    except repo.NotFound:
        flash("Rom eller Dyr finnes ikke i databasen.", "error")
        return render_template("stays.html", stays=stays, pets=pets, rooms=rooms, form=request.form)
    except repo.InvalidDate:
        flash("Én eller begge datoer er ugyldige.", "error")
        return render_template("stays.html", stays=stays, pets=pets, rooms=rooms, form=request.form)
    except repo.RoomUnavailable:
        flash("Dette rommet er opptatt eller delvis opptatt for disse datoene.", "error")
        return render_template("stays.html", stays=stays, pets=pets, rooms=rooms, form=request.form)
    except repo.PetUnavailable:
        flash("Dette dyret er opptatt eller delvis opptatt for disse datoene.", "error")
        return render_template("stays.html", stays=stays, pets=pets, rooms=rooms, form=request.form)

    flash("Oppholdet ble opprettet.", "success")
    return redirect(url_for("stays.stays_list"))



@bp.route("/opphold/ny", methods=["GET", "POST"])
def add_new_stay():
    pets = repo.get_all_pets()
    rooms = repo.get_all_rooms()

    if not pets:
        flash("Du må registrere minst ett dyr før du kan lage et opphold.", "error")
        return render_template("pets.html", pets=pets)
    elif not rooms:
        flash("Du må registrere minst ett rom før du kan lage et opphold.", "error")
        return render_template("rooms.html", rooms=rooms)
    else:
        form, errors = {}, {}
        if request.method == "POST":
            form, errors = validate_stay(request.form)
            if not errors:
                try:
                    new_id = repo.add_new_stay(form["pet_id"], form["room_id"], form["check_in"], form["check_out"])  # 2. save
                except repo.PetUnavailable:
                    errors["pet_id"] = "Dyret er allerede booket mellom disse datoene."
                except repo.RoomUnavailable:
                    errors["room_id"] = "Rommet er booket mellom disse datoene."
                except repo.InvalidDate:
                    errors["check_in"] = "Én eller begge datoer er ugyldige."
                else:
                    flash(f"Dyreopphold #{new_id} er opprettet.", "success")
                    return redirect(url_for("stays.stay_detail", stay_id=new_id))
        return render_template("stay_form.html", form=form, errors=errors, pets=pets, rooms=rooms)



@bp.route("/opphold/<int:stay_id>/endre-datoer", methods=["POST"])
def edit_stay_dates(stay_id):
    stay = repo.get_stay(stay_id)
    if stay is None:
        abort(404)

    error, warning = validate_date_change(request.form, stay["check_in"].isoformat(), stay["check_out"].isoformat())
    if not error and not warning:
        check_in = request.form.get("check_in")
        check_out = request.form.get("check_out")
        try:
            repo.edit_stay_dates(
                stay_id,
                stay["pet_id"],
                stay["room_id"],
                check_in,
                check_out
            )
        except repo.InvalidDate:
            flash("Ugyldig dato. Utsjekk må være etter innsjekk.", "error")
        except repo.PetUnavailable:
            flash("Dyret er allerede booket i denne perioden.", "error")
        except repo.RoomUnavailable:
            flash("Rommet er allerede opptatt i denne perioden.", "error")
        else:
            flash("Datoene er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("stays.stay_detail", stay_id=stay_id))



@bp.route("/opphold/<int:stay_id>/endre-dyr", methods=["POST"])
def edit_stay_pet(stay_id):
    stay = repo.get_stay(stay_id)
    if stay is None:
        abort(404)

    error, warning = validate_pet_change(request.form, stay["pet_id"])
    if not error and not warning:
        new_pet_id = request.form.get("pet_id")
        try:
            repo.edit_stay_pet(
                stay_id,
                new_pet_id,
                stay["check_in"].isoformat(),
                stay["check_out"].isoformat()
            )
        except repo.PetUnavailable:
            flash("Kjæledyret er allerede booket eller delvis booket for datoene på dette oppholdet.", "error")
        except repo.InvalidDate:
            flash("Datoene for oppholdet er ugyldige.", "error")
        except repo.NotFound:
            flash("Oppholdet eller dyret ble ikke funnet i databasen. Prøv igjen.", "error")
        else:
            flash("Kjæledyr er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("stays.stay_detail", stay_id=stay_id))



@bp.route("/opphold/<int:stay_id>/endre-rom", methods=["POST"])
def edit_stay_room(stay_id):
    stay = repo.get_stay(stay_id)
    if stay is None:
        abort(404)

    error, warning = validate_room_change(request.form, stay["room_id"])
    if not error and not warning:
        new_room_id = request.form.get("room_id")
        try:
            repo.edit_stay_room(
                stay_id,
                new_room_id,
                stay["check_in"].isoformat(),
                stay["check_out"].isoformat()
            )
        except repo.RoomUnavailable:
            flash("Rommet er allerede booket eller delvis booket for datoene på dette oppholdet.", "error")
        except repo.InvalidDate:
            flash("Datoene for oppholdet er ugyldige.", "error")
        except repo.NotFound:
            flash("Oppholdet eller rommet ble ikke funnet i databasen. Prøv igjen.", "error")
        else:
            flash("Romnummer er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("stays.stay_detail", stay_id=stay_id))



@bp.route("/opphold/<int:stay_id>/slett", methods=["POST"])
def delete_stay(stay_id):
    try:
        repo.delete_stay(stay_id)
    except repo.NotFound:
        abort(404)

    flash(f"Opphold #{stay_id} er slettet.", "success")
    return redirect(url_for("stays.stays_list"))