from flask import Flask
from config.database import setup_database
from views.producto_view import producto_bp
from consumers.consumer_productos import start_consumer
from threading import Thread

def create_app():
    app = Flask(__name__)
    setup_database(app)
    app.register_blueprint(producto_bp, url_prefix="/api")
    return app

if __name__ == "__main__":
    app = create_app()

    t = Thread(target=start_consumer, args=(app,), daemon=True)
    t.start()

    app.run(debug=True, host="0.0.0.0", port=5000)
