import mysql.connector
from datetime import datetime

from db import get_connection



# ======== Error Classes ======== #

class InvalidDate(Exception):
    """Date is not valid."""

class InvalidEmail(Exception):
    """Email is not valid."""

class InvalidId(Exception):
    """Id is not valid."""

class NotFound(Exception):
    """Row could not be found with this ID."""

class DuplicateContactInfo(Exception):
    """Contact information is already in use for another user."""

class DuplicateRoomInfo(Exception):
    """Room information is already in use for another room."""

class PetUnavailable(Exception):
    """Pet is already booked for these dates."""

class RoomUnavailable(Exception):
    """Room is already booked for these dates."""



# ======== Input Validations ======== #

def validate_dates(check_in, check_out):
    """Validate check-in and check-out dates."""
    try:
        start = datetime.strptime(check_in, "%Y-%m-%d").date()
        end = datetime.strptime(check_out, "%Y-%m-%d").date()
    except ValueError:
        raise InvalidDate("Dates entered are not valid.")

    if end <= start:
        raise InvalidDate("The check-out cannot be earlier than the check-in date.")


def validate_email(email):
    """Validate email format with different sets of rules."""
    if not email:
        raise InvalidEmail("Email cannot be empty.")
    if email.count("@") != 1:
        raise InvalidEmail("Email must contain exactly one '@'.")

    local, domain = email.split("@")

    if not local:
        raise InvalidEmail("Email cannot start with '@'.")
    if not domain:
        raise InvalidEmail("Email must contain a domain.")
    if "." not in domain:
        raise InvalidEmail("Email domain must contain a '.'.")
    if local.startswith(".") or local.endswith("."):
        raise InvalidEmail("Email username cannot start or end with '.'.")
    if domain.startswith(".") or domain.endswith("."):
        raise InvalidEmail("Email domain cannot start or end with '.'.")
    if ".." in domain:
        raise InvalidEmail("Email domain cannot contain consecutive dots.")


def validate_int(num):
    """Validate integer format."""
    try:
        int_num = int(num)
    except ValueError:
        raise InvalidId(f'Input "{num}" is not an integer.')
    return int_num


def validate_float(num):
    """Validate float format."""
    try:
        num = float(num)
    except ValueError:
        raise ValueError("Input is not a decimal number.")
    return num


def pet_availability(pet_id, check_in, check_out, exclude_stay_id=None):
    """Check if current pet is already booked for a stay."""
    start = datetime.strptime(check_in, "%Y-%m-%d").date()
    end = datetime.strptime(check_out, "%Y-%m-%d").date()

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT pet_id, check_in, check_out
            FROM stays
            WHERE pet_id = %s
            AND check_in < %s
            AND check_out > %s
            AND (%s IS NULL OR stay_id != %s)
            LIMIT 1
        """, (pet_id, end, start, exclude_stay_id, exclude_stay_id))

        if cursor.fetchone():
            raise PetUnavailable(f"Pet #{pet_id} has a stay booked that collides with these dates.")

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def room_availability(room_id, check_in, check_out, exclude_stay_id=None):
    """Check if current room is already booked for a stay."""
    start = datetime.strptime(check_in, "%Y-%m-%d").date()
    end = datetime.strptime(check_out, "%Y-%m-%d").date()

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT room_id, check_in, check_out
            FROM stays
            WHERE room_id = %s
            AND check_in < %s
            AND check_out > %s
            AND (%s IS NULL OR stay_id != %s)
            LIMIT 1
        """, (room_id, end, start, exclude_stay_id, exclude_stay_id))

        if cursor.fetchone():
            raise RoomUnavailable(f"Room #{room_id} has a stay booked that collides with these dates.")

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def _stay_exists(stay_id):
    """Check if stay exists in database."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM stays WHERE stay_id = %s LIMIT 1", (stay_id,))
        if not cursor.fetchone():
            raise NotFound(f"Stay #{stay_id} does not exist.")

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def _pet_exists(pet_id):
    """Check if pet exists in database."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM pets WHERE pet_id = %s LIMIT 1", (pet_id,))
        if not cursor.fetchone():
            raise NotFound(f"Pet #{pet_id} does not exist.")

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def _room_exists(room_id):
    """Check if room exists in database."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM rooms WHERE room_id = %s LIMIT 1", (room_id,))
        if not cursor.fetchone():
            raise NotFound(f"Room #{room_id} does not exist.")

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def _owner_exists(owner_id):
    """Check if owner exists in database."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM owners WHERE owner_id = %s LIMIT 1", (owner_id,))
        if not cursor.fetchone():
            raise NotFound(f"Owner #{owner_id} does not exist.")

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



# ======== SQL Functions ======== #

def get_all_stays():
    """Return every registered stay with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.stay_id,
            s.check_in,
            s.check_out,
            p.name AS pet_name,
            p.species,
            p.breed,
            o.name AS owner_name,
            o.email,
            o.phone,
            r.room_number,
            r.room_type,
            r.daily_rate
            FROM stays s
            JOIN pets p ON s.pet_id = p.pet_id
            JOIN owners o ON p.owner_id = o.owner_id
            JOIN rooms r ON s.room_id = r.room_id
            ORDER BY s.stay_id ASC
        """)
        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_stay(stay_id):
    """Return specific stay with stay_id."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.stay_id,
            s.check_in,
            s.check_out,
            s.room_id,
            s.pet_id,
            p.name AS pet_name,
            p.species,
            p.breed,
            o.name AS owner_name,
            o.email,
            o.phone,
            r.room_number,
            r.room_type,
            r.daily_rate
            FROM stays s
            JOIN pets p ON s.pet_id = p.pet_id
            JOIN owners o ON p.owner_id = o.owner_id
            JOIN rooms r ON s.room_id = r.room_id
            WHERE s.stay_id = %s
            LIMIT 1
        """, (stay_id,))
        return cursor.fetchone()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_all_owners():
    """Return every registered owner with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT owner_id, name, phone, email
            FROM owners
            ORDER BY owner_id ASC
        """)
        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_owner(owner_id):
    """Return every registered owner with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT owner_id, name, phone, email
            FROM owners
            WHERE owner_id = %s
            LIMIT 1
        """, (owner_id,))
        return cursor.fetchone()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_owner_pets(owner_id):
    """Return every registered pet for an owner with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT pet_id, name, species, breed
            FROM pets
            WHERE owner_id = %s
        """, (owner_id,))
        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_all_pets():
    """Return every registered pet with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.pet_id, p.name AS pet_name, p.species, p.breed, o.owner_id, o.name AS owner_name, o.phone, o.email
            FROM pets p
            JOIN owners o ON p.owner_id = o.owner_id
            ORDER BY pet_id ASC
        """)
        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_pet(pet_id):
    """Return every registered pet with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.pet_id, p.name AS pet_name, p.species, p.breed, o.owner_id, o.name AS owner_name, o.phone, o.email
            FROM pets p
            JOIN owners o ON p.owner_id = o.owner_id
            WHERE p.pet_id = %s
            LIMIT 1
        """, (pet_id,))
        return cursor.fetchone()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_pet_stays(pet_id):
    """Return every registered stay for a pet with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
            s.stay_id, s.check_in, s.check_out, r.room_id, r.room_number
            FROM stays s
            JOIN rooms r ON s.room_id = r.room_id
            WHERE pet_id = %s
        """, (pet_id,))
        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_all_rooms():
    """Return every registered room with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT room_id, room_number, room_type, daily_rate
            FROM rooms
            ORDER BY room_id ASC
        """)
        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def get_room(room_id):
    """Return every registered room with additional information."""
    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT room_id, room_number, room_type, daily_rate
            FROM rooms
            WHERE room_id = %s
            LIMIT 1
        """, (room_id,))
        return cursor.fetchone()

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def add_new_stay(pet_id, room_id, check_in, check_out):
    """Add new stay to the database with input validation and error handling."""
    if not pet_id or not room_id or not check_in or not check_out:
        raise ValueError("Please fill out every field.")

    pet_id = validate_int(pet_id)
    _pet_exists(pet_id)
    room_id = validate_int(room_id)
    _room_exists(room_id)

    validate_dates(check_in, check_out)
    pet_availability(pet_id, check_in, check_out)
    room_availability(room_id, check_in, check_out)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO stays (pet_id, room_id, check_in, check_out) VALUES (%s, %s, %s, %s)",
            (pet_id, room_id, check_in, check_out)
        )
        conn.commit()
        return cursor.lastrowid

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1292:
            raise InvalidDate("Date entered is not valid.") from err
        elif err.errno == 1452:
            raise NotFound(f"Pet #{pet_id} or Room #{room_id} was not found in the database.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def add_new_owner(name, phone, email):
    """Add new owner to the database with input validation and error handling."""
    if not name or not phone or not email:
        raise ValueError("Please fill out every field.")

    name = name.strip().title()
    phone = phone.strip()
    email = email.strip().lower()

    validate_email(email)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO owners (name, phone, email) VALUES (%s, %s, %s)",
            (name, phone, email)
        )
        conn.commit()
        return cursor.lastrowid

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1406:
            raise ValueError("One or more values exceeds max input length.") from err
        elif err.errno == 1062:
            raise DuplicateContactInfo("Email or phone number is already in use.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def add_new_pet(owner_id, name, species, breed):
    """Add new pet to the database with input validation and error handling."""
    if not owner_id or not name or not species or not breed:
        raise ValueError("Please fill out every field.")

    owner_id = validate_int(owner_id)
    _owner_exists(owner_id)

    name = name.strip().capitalize()
    species = species.strip().title()
    breed = breed.strip().capitalize()

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO pets (owner_id, name, species, breed) VALUES (%s, %s, %s, %s)",
            (owner_id, name, species, breed)
        )
        conn.commit()
        return cursor.lastrowid

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1452:
            raise NotFound(f"Owner #{owner_id} was not found in the database.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def add_new_room(room_number, room_type, daily_rate):
    """Add new room to the database with input validation and error handling."""
    if not room_number or not room_type or not daily_rate:
        raise ValueError("Please fill out every field.")

    room_number = room_number.strip().upper()
    room_type = room_type.strip().capitalize()
    daily_rate = validate_float(daily_rate)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO rooms (room_number, room_type, daily_rate) VALUES (%s, %s, %s)",
            (room_number, room_type, daily_rate)
        )
        conn.commit()
        return cursor.lastrowid

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1062:
            raise DuplicateRoomInfo("Room number is already in use.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_stay_pet(stay_id, pet_id, check_in, check_out):
    """Edit pet for a stay."""
    if not stay_id or not pet_id:
        raise ValueError("Stay ID or Pet ID was not parsed with the pet change.")
    elif not check_in or not check_out:
        raise ValueError("Check-in-out dates was not parsed with the pet change.")

    stay_id = validate_int(stay_id)
    _stay_exists(stay_id)
    pet_id = validate_int(pet_id)
    _pet_exists(pet_id)

    validate_dates(check_in, check_out)
    pet_availability(pet_id, check_in, check_out, stay_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE stays
            SET pet_id = %s
            WHERE stay_id = %s
        """, (pet_id, stay_id))

        conn.commit()

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1452:
            raise NotFound(f"Pet #{pet_id} was not found in the database.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_stay_room(stay_id, room_id, check_in, check_out):
    """Edit room for a stay."""
    if not stay_id or not room_id:
        raise ValueError("Stay ID or Room ID was not parsed with the room change.")
    elif not check_in or not check_out:
        raise ValueError("Check-in-out dates was not parsed with the room change.")

    stay_id = validate_int(stay_id)
    _stay_exists(stay_id)
    room_id = validate_int(room_id)
    _room_exists(room_id)

    validate_dates(check_in, check_out)
    room_availability(room_id, check_in, check_out, stay_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
                UPDATE stays
                SET room_id = %s
                WHERE stay_id = %s
            """, (room_id, stay_id))

        conn.commit()

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1452:
            raise NotFound(f"Room #{room_id} was not found in the database.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_stay_dates(stay_id, pet_id, room_id, check_in, check_out):
    """Edit room for a stay."""
    if not stay_id or not check_in or not check_out:
        raise ValueError("Stay ID or dates was not parsed with the room change.")
    elif not pet_id or not room_id:
        raise ValueError("Pet ID or Room ID was not parsed with the pet change.")

    stay_id = validate_int(stay_id)
    _stay_exists(stay_id)
    pet_id = validate_int(pet_id)
    _pet_exists(pet_id)
    room_id = validate_int(room_id)
    _room_exists(room_id)

    validate_dates(check_in, check_out)
    pet_availability(pet_id, check_in, check_out, stay_id)
    room_availability(room_id, check_in, check_out, stay_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
                UPDATE stays
                SET check_in = %s, check_out = %s
                WHERE stay_id = %s
            """, (check_in, check_out, stay_id))

        conn.commit()

    except mysql.connector.Error:
        conn.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def delete_stay(stay_id):
    """Delete stay from the database with input validation and error handling."""
    if not stay_id:
        raise ValueError("Stay ID was not parsed with the deletion.")

    stay_id = validate_int(stay_id)
    _stay_exists(stay_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM stays
            WHERE stay_id = %s
        """, (stay_id,))

        if cursor.rowcount == 0:
            raise NotFound(f"Stay #{stay_id} was not found in the database.")
        conn.commit()

    except mysql.connector.Error:
        conn.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_room_number(room_id, room_number):
    """Edit room number for a room."""
    if not room_id or not room_number:
        raise ValueError("Room ID or Room number was not parsed with the room change.")

    room_id = validate_int(room_id)
    _room_exists(room_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
                UPDATE rooms
                SET room_number = %s
                WHERE room_id = %s
            """, (room_number, room_id))

        conn.commit()

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1062:
            raise DuplicateRoomInfo("Romnummeret er allerede i bruk.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_room_type(room_id, room_type):
    """Edit room number for a room."""
    if not room_id or not room_type:
        raise ValueError("Room ID or Room type was not parsed with the room change.")

    room_id = validate_int(room_id)
    _room_exists(room_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
                UPDATE rooms
                SET room_type = %s
                WHERE room_id = %s
            """, (room_type, room_id))

        conn.commit()

    except mysql.connector.Error:
        conn.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_room_price(room_id, daily_rate):
    """Edit room number for a room."""
    if not room_id or not daily_rate:
        raise ValueError("Room ID or Room price was not parsed with the room change.")

    room_id = validate_int(room_id)
    _room_exists(room_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
                UPDATE rooms
                SET daily_rate = %s
                WHERE room_id = %s
            """, (daily_rate, room_id))

        conn.commit()

    except mysql.connector.Error:
        conn.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_owner_info(owner_id, name, email, phone):
    """Edit owner info."""
    if not name or not email or not phone or not email:
        raise ValueError("Owner info was not parsed with the owner change.")
    elif not owner_id:
        raise ValueError("Owner id was not parsed with the owner change.")

    owner_id = validate_int(owner_id)
    _owner_exists(owner_id)
    email = email.strip().lower()
    validate_email(email)
    phone = phone.strip()

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE owners
            SET name = %s, email = %s, phone = %s
            WHERE owner_id = %s
        """, (name, email, phone, owner_id))

        conn.commit()

    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1062:
            raise DuplicateContactInfo("Email or phone number is already in use.") from err
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_pet_info(pet_id, name, species, breed):
    """Edit pet info."""
    if not name or not species or not breed:
        raise ValueError("Pet info was not parsed with the pet change.")
    elif not pet_id:
        raise ValueError("Pet id was not parsed with the pet change.")

    pet_id = validate_int(pet_id)
    _pet_exists(pet_id)
    name = name.strip()
    species = species.strip().capitalize()
    breed = breed.strip().capitalize()

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE pets
            SET name = %s, species = %s, breed = %s
            WHERE pet_id = %s
        """, (name, species, breed, pet_id))

        conn.commit()

    except mysql.connector.Error:
        conn.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()



def edit_pet_owner(pet_id, owner_id):
    """Edit pet owner."""
    if not pet_id or not owner_id:
        raise ValueError("Pet id or Owner id was not parsed with the pet change.")

    pet_id = validate_int(pet_id)
    _pet_exists(pet_id)
    owner_id = validate_int(owner_id)
    _owner_exists(owner_id)

    conn = get_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE pets
            SET owner_id = %s
            WHERE pet_id = %s
        """, (owner_id, pet_id))

        conn.commit()

    except mysql.connector.Error:
        conn.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()