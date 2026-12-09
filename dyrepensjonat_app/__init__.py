import os
import mysql.connector
from dotenv import load_dotenv
from flask import Flask, render_template

from . import stays, rooms, pets, owners

load_dotenv()


def create_app():
    app = Flask(__name__)

    # SECRET_KEY for flash()
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    # Blueprints
    app.register_blueprint(stays.bp)
    app.register_blueprint(rooms.bp)
    app.register_blueprint(pets.bp)
    app.register_blueprint(owners.bp)

    @app.route("/")
    def home():
        return render_template("home.html")

    @app.errorhandler(404)
    def not_found(err):
        return render_template("error.html", code=404, message="Denne siden eksisterer ikke."), 404

    @app.errorhandler(400)
    def bad_request(err):
        return render_template("error.html", code=400, message=err.description), 400

    @app.errorhandler(mysql.connector.Error)
    def database_error(err):
        app.logger.error("Database error: %s", err.errno)
        return render_template("error.html", code=500, message="Noe gikk galt med databasen. Vennligst, prøv igjen."), 500


    return app