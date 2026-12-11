from datetime import datetime

def validate_stay(form):
    data = {
        "pet_id": form.get("pet_id", "").strip(),
        "room_id": form.get("room_id", "").strip(),
        "check_in": form.get("check_in", "").strip().lower(),
        "check_out": form.get("check_out", "").strip().upper(),
    }
    errors = {}
    if not data["pet_id"]:
        errors["pet_id"] = "Velg et kjæledyr."
    if not data["room_id"]:
        errors["room_id"] = "Velg et rom."
    if not data["check_in"]:
        errors["check_in"] = "Velg innsjekksdato."
    if data["check_in"]:
        try:
            datetime.strptime(data["check_in"], "%Y-%m-%d").date()
        except ValueError:
            errors["check_in"] = "Ugyldig innsjekksdato."
    if not data["check_out"]:
        errors["check_out"] = "Velg utsjekksdato."
    if data["check_out"]:
        try:
            datetime.strptime(data["check_out"], "%Y-%m-%d").date()
        except ValueError:
            errors["check_out"] = "Ugyldig utsjekksdato."
    if data["check_in"] and data["check_out"]:
        try:
            check_in_format = datetime.strptime(data["check_in"], "%Y-%m-%d").date()
            check_out_format = datetime.strptime(data["check_out"], "%Y-%m-%d").date()
            if check_in_format >= check_out_format:
                errors["check_out"] = "Utsjekk må være etter innsjekksdato."
        except ValueError:
            errors["check_in"] = "Én eller flere datoer er ugyldige."

    return data, errors



def validate_date_change(form, check_in, check_out):
    data = {
        "check_in": form.get("check_in", "").strip(),
        "check_out": form.get("check_out", "").strip(),
    }
    error, warning = "", ""
    if not data["check_in"]:
        error = "Du må oppgi en dato for innsjekk."
    elif not data["check_out"]:
        error = "Du må oppgi en dato for utsjekk."
    elif check_in == data["check_in"] and check_out == data["check_out"]:
        warning = "Du endret ingen av datoene."
    else:
        try:
            start = datetime.strptime(data["check_in"], "%Y-%m-%d").date()
            end = datetime.strptime(data["check_out"], "%Y-%m-%d").date()
        except ValueError:
            error = "Én eller flere datoer er ugyldige."
        else:
            if start >= end:
                error = "Utsjekk må være etter innsjekksdato."

    return error, warning



def validate_pet_change(form, current_pet_id):
    data = {
        "pet_id": form.get("pet_id", "").strip(),
    }
    error, warning = "", ""
    if not data["pet_id"]:
        error = "Velg et kjæledyr."
    else:
        try:
            pet_id = int(data["pet_id"])
            current_pet_id = int(current_pet_id)
        except ValueError:
            error = "Kjæledyr ID må være et gyldig tall."
        else:
            if pet_id == current_pet_id:
                warning = "Samme dyr ble valgt."

    return error, warning



def validate_room_change(form, current_room_id):
    data = {
        "room_id": form.get("room_id", "").strip(),
    }
    error, warning = "", ""
    if not data["room_id"]:
        error = "Velg et rom."
    else:
        try:
            room_id = int(data["room_id"])
            current_room_id = int(current_room_id)
        except ValueError:
            error = "Rom ID må være et gyldig tall."
        else:
            if room_id == current_room_id:
                warning = "Samme rom ble valgt."

    return error, warning



def validate_room_number_change(form, current_room_number):
    data = {
        "room_number": form.get("room_number", "").strip(),
    }
    error, warning = "", ""
    if not data["room_number"]:
        error = "Du må oppgi et romnummer"
    elif len(data["room_number"]) > 10:
        error = "Romnummer kan ikke overstige 10 tegn."
    elif data["room_number"] == current_room_number:
        warning = "Romnummeret er identisk med det forrige."

    return error, warning



def validate_room_type_change(form, current_room_type):
    data = {
        "room_type": form.get("room_type", "").strip(),
    }
    error, warning = "", ""
    if not data["room_type"]:
        error = "Du må oppgi en romtype."
    elif len(data["room_type"]) > 40:
        error = "Romtype kan ikke overstige 40 tegn."
    elif data["room_type"] == current_room_type:
        warning = "Romtype er identisk med det forrige."

    return error, warning



def validate_daily_rate_change(form, current_daily_rate):
    data = {
        "daily_rate": form.get("daily_rate", "").strip(),
    }
    error, warning = "", ""
    if not data["daily_rate"]:
        error = "Du må oppgi en pris for rommet."
    elif data["daily_rate"] == current_daily_rate:
        warning = "Prisen er identisk med den forrige."
    else:
        try:
            daily_rate = float(data["daily_rate"])
        except ValueError:
            error = "Prisen må være et gyldig tall."
        else:
            if daily_rate <= 0:
                error = "Prisen må være større enn 0."
            elif daily_rate == float(current_daily_rate):
                warning = "Prisen er identisk med den forrige."

    return error, warning



def validate_owner_info_change(form, current_name, current_email, current_phone):
    data = {
        "owner_name": form.get("owner_name", "").strip(),
        "owner_email": form.get("owner_email", "").strip(),
        "owner_phone": form.get("owner_phone", "").strip(),
    }
    error, warning = "", ""
    if not data["owner_name"] or not data["owner_email"] or not data["owner_phone"]:
        error = "Et eller flere felter er tomme."
    elif len(data["owner_name"]) > 100:
        error = "Navn kan ikke overstige 100 tegn."
    elif len(data["owner_email"]) > 120:
        error = "E-post kan ikke overstige 120 tegn."
    elif len(data["owner_phone"]) > 20:
        error = "Telefonnummer kan ikke overstige 20 tegn."
    elif data["owner_name"] == current_name and data["owner_email"] == current_email and data["owner_phone"] == current_phone:
        warning = "Du endret ingen data."

    return error, warning



def validate_pet_info_change(form, current_name, current_species, current_breed):
    data = {
        "pet_name": form.get("pet_name", "").strip(),
        "pet_species": form.get("pet_species", "").strip(),
        "pet_breed": form.get("pet_breed", "").strip(),
    }
    error, warning = "", ""
    if not data["pet_name"] or not data["pet_species"] or not data["pet_breed"]:
        error = "Et eller flere felter er tomme."
    elif len(data["pet_name"]) > 80:
        error = "Navn kan ikke overstige 80 tegn."
    elif len(data["pet_species"]) > 40:
        error = "Rasenavn kan ikke overstige 40 tegn."
    elif len(data["pet_breed"]) > 80:
        error = "Dyreartnavn kan ikke overstige 80 tegn."
    elif data["pet_name"] == current_name and data["pet_species"] == current_species and data["pet_breed"] == current_breed:
        warning = "Du endret ingen dyreopplysninger."

    return error, warning



def validate_pet_owner_change(form, current_owner_id):
    data = {
        "owner_id": form.get("owner_id", "").strip(),
    }
    error, warning = "", ""
    if not data["owner_id"]:
        error = "Finner ikke eier ID."
    else:
        try:
            owner_id = int(data["owner_id"])
            current_owner_id = int(current_owner_id)
        except ValueError:
            error = "Eier ID må være et gyldig tall."

        else:
            if owner_id == current_owner_id:
                warning = "Samme eier ble valgt."

    return error, warning



def validate_new_room(form):
    data = {
        "room_number": form.get("room_number", "").strip(),
        "room_type": form.get("room_type", "").strip(),
        "daily_rate": form.get("daily_rate", "").strip(),
    }
    error = ""
    if not data["room_number"] or not data["room_type"] or not data["daily_rate"]:
        error = "Et eller flere felter er tomme."
    elif len(data["room_number"]) > 10:
        error = "Romnummer kan ikke overstige 10 tegn."
    elif len(data["room_type"]) > 40:
        error = "Romnummer kan ikke overstige 40 tegn."
    else:
        try:
            daily_rate = float(data["daily_rate"])
        except ValueError:
            error = "Prisen oppgitt er ugyldig."

        if daily_rate <= 0:
            error = "Dagsprisen kan ikke være 0 eller mindre."

    return error



def validate_new_stay(form):
    data = {
        "pet_id": form.get("pet_id", "").strip(),
        "room_id": form.get("room_id", "").strip(),
        "check_in": form.get("check_in", "").strip(),
        "check_out": form.get("check_out", "").strip(),
    }
    error = ""
    if not data["pet_id"] or not data["room_id"] or not data["check_in"] or not data["check_out"]:
        error = "Et eller flere felter er tomme."
    else:
        try:
            int(data["pet_id"])
            int(data["room_id"])
        except ValueError:
            error = "Kjæledyr ID eller Rom ID er ugyldige."

        try:
            check_in = datetime.strptime(data["check_in"], "%Y-%m-%d").date()
            check_out = datetime.strptime(data["check_out"], "%Y-%m-%d").date()
            if check_in >= check_out:
                error = "Utsjekksdato må være etter innsjekksdato."
        except ValueError:
            error = "Én eller begge datoer er ugyldige."

    return error



def validate_new_owner(form):
    data = {
        "name": form.get("name", "").strip(),
        "email": form.get("email", "").strip(),
        "phone": form.get("phone", "").strip(),
    }
    error = ""
    if not data["name"] or not data["email"] or not data["phone"]:
        error = "Et eller flere felter er tomme."
    elif len(data["name"]) > 100:
        error = "Navn kan ikke overstige 100 tegn."
    elif len(data["email"]) > 120:
        error = "E-post kan ikke overstige 120 tegn."
    elif len(data["phone"]) > 20:
        error = "Telefonnummer kan ikke overstige 20 tegn."

    return error



def validate_new_pet(form):
    data = {
        "owner_id": form.get("owner_id", "").strip(),
        "name": form.get("name", "").strip(),
        "species": form.get("species", "").strip(),
        "breed": form.get("breed", "").strip(),
    }
    error = ""
    if not data["name"] or not data["species"] or not data["breed"] or not data["owner_id"]:
        error = "Et eller flere felter er tomme."
    elif len(data["name"]) > 80:
        error = "Navn kan ikke overstige 80 tegn."
    elif len(data["species"]) > 40:
        error = "Rase kan ikke overstige 40 tegn."
    elif len(data["breed"]) > 80:
        error = "Dyreart kan ikke overstige 80 tegn."
    else:
        try:
            int(data["owner_id"])
        except ValueError:
            error = "Eier ID er ugyldige."

    return error