"""Starts the web app. Run it from the project folder: python run.py"""
from dyrepensjonat_app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)