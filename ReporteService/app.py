from flask import Flask
from views.reporte_view import reporte_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(reporte_bp)
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5002)