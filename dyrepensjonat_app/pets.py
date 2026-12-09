from flask import Blueprint, render_template, abort
import dyrepensjonat_repo as repo

bp = Blueprint("pets", __name__)


@bp.route("/alle-dyr")
def pets_list():
    pets = repo.get_all_pets()
    return render_template("pets.html", pets=pets)


@bp.route("/dyr/<int:pet_id>")
def pet_detail(pet_id):
    pet = repo.get_pet(pet_id)
    if pet is None:
        abort(404)
    return render_template("pet.html", pet=pet)