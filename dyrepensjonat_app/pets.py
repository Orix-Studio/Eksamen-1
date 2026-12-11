from flask import Blueprint, render_template, abort, request, flash, redirect, url_for
import dyrepensjonat_repo as repo
from .validation import validate_pet_info_change, validate_pet_owner_change, validate_new_pet

bp = Blueprint("pets", __name__)


@bp.route("/alle-dyr")
def pets_list():
    pets = repo.get_all_pets()
    owners = repo.get_all_owners()
    return render_template("pets.html", pets=pets, owners=owners)



@bp.route("/dyr/<int:pet_id>")
def pet_detail(pet_id):
    pet = repo.get_pet(pet_id)
    stays = repo.get_pet_stays(pet_id)
    owners = repo.get_all_owners()
    if pet is None:
        abort(404)
    return render_template("pet.html", pet=pet, stays=stays, owners=owners)



@bp.route("/alle-dyr/ny", methods=["POST"])
def create_new_pet():
    pets = repo.get_all_pets()
    owners = repo.get_all_owners()

    owner_id = request.form.get("owner_id")
    name = request.form.get("name")
    species = request.form.get("species")
    breed = request.form.get("breed")

    error = validate_new_pet(request.form)
    if error:
        flash(error, "error")
        return render_template("pets.html", pets=pets, owners=owners, form=request.form)
    try:
        repo.add_new_pet(
            owner_id,
            name,
            species,
            breed
        )
    except repo.NotFound:
        flash("Eier ble ikke funnet i databasen.", "error")
        return render_template("pets.html", pets=pets, owners=owners, form=request.form)
    flash("Kjæledyr ble opprettet.", "success")
    return redirect(url_for("pets.pets_list"))



@bp.route("/dyr/<int:pet_id>/endre-opplysninger", methods=["POST"])
def edit_pet_info(pet_id):
    pet = repo.get_pet(pet_id)
    if pet is None:
        abort(404)

    error, warning = validate_pet_info_change(request.form, pet["pet_name"], pet["species"], pet["breed"])
    name = request.form.get("pet_name")
    species = request.form.get("pet_species")
    breed = request.form.get("pet_breed")
    if not error and not warning:
        try:
            repo.edit_pet_info(
                pet_id,
                name,
                species,
                breed
            )
        except repo.InvalidId:
            flash("Pet ID is invalid", "error")
        except repo.NotFound:
            flash("Pet was not found in the database.", "error")
        else:
            flash("Dyreopplysninger er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("pets.pet_detail", pet_id=pet_id))



@bp.route("/dyr/<int:pet_id>/endre-eier", methods=["POST"])
def edit_pet_owner(pet_id):
    pet = repo.get_pet(pet_id)
    if pet is None:
        abort(404)

    error, warning = validate_pet_owner_change(request.form, pet["owner_id"])
    owner_id = request.form.get("owner_id")
    if not error and not warning:
        try:
            repo.edit_pet_owner(
                pet_id,
                owner_id
            )
        except repo.InvalidId:
            flash("Pet ID or Owner ID is invalid", "error")
        except repo.NotFound:
            flash("Pet or Owner was not found in the database.", "error")
        else:
            flash("Eier oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("pets.pet_detail", pet_id=pet_id))