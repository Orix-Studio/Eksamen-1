from flask import Blueprint, render_template, abort, request, flash, redirect, url_for
import dyrepensjonat_repo as repo
from .validation import validate_owner_info_change, validate_new_owner

bp = Blueprint("owners", __name__)


@bp.route("/alle-eiere")
def owners_list():
    owners = repo.get_all_owners()
    return render_template("owners.html", owners=owners)



@bp.route("/eier/<int:owner_id>")
def owner_detail(owner_id):
    owner = repo.get_owner(owner_id)
    owner_pets = repo.get_owner_pets(owner_id)
    if owner is None:
        abort(404)
    return render_template("owner.html", owner=owner, pets=owner_pets)



@bp.route("/alle-eiere/ny", methods=["POST"])
def create_new_owner():
    owners = repo.get_all_owners()

    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")

    error = validate_new_owner(request.form)
    if error:
        flash(error, "error")
        return render_template("owners.html", owners=owners, form=request.form)
    try:
        repo.add_new_owner(
            name,
            phone,
            email
        )
    except repo.DuplicateContactInfo:
        flash("E-post eller telefonnummer er allerede i bruk.", "error")
        return render_template("owners.html", owners=owners, form=request.form)
    except repo.InvalidEmail:
        flash("Ugyldig e-post.", "error")
        return render_template("owners.html", owners=owners, form=request.form)
    flash("Eier ble opprettet.", "success")
    return redirect(url_for("owners.owners_list"))



@bp.route("/eier/<int:owner_id>/endre-opplysninger", methods=["POST"])
def edit_owner_info(owner_id):
    owner = repo.get_owner(owner_id)
    if owner is None:
        abort(404)

    error, warning = validate_owner_info_change(request.form, owner["name"], owner["email"], owner["phone"])
    name = request.form.get("owner_name")
    email = request.form.get("owner_email")
    phone = request.form.get("owner_phone")
    if not error and not warning:
        try:
            repo.edit_owner_info(
                owner_id,
                name,
                email,
                phone
            )
        except repo.DuplicateContactInfo:
            flash("E-post eller telefonnummer er allerede i bruk.", "error")
        except repo.InvalidEmail:
            flash("Ugyldig e-post.")
        else:
            flash("Eierinformasjon er oppdatert.", "success")
    elif warning and not error:
        flash(warning, "warning")
    else:
        flash(error, "error")
    return redirect(url_for("owners.owner_detail", owner_id=owner_id))