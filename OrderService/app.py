from flask import Flask
from views.order_view import order_bp

def create_app():
    app = Flask(__name__)

    app.register_blueprint(order_bp, url_prefix="/api")

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5001)
