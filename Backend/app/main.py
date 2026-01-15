from flask import Flask, jsonify
from flask_cors import CORS
from http import HTTPStatus
from app.database.db import engine, Base # ייבוא מהקובץ db.py שלך
from app.api.members_routes import member_bp
from app.api.classes_routes import class_bp
from app.api.subscriptions_routes import subscription_bp

app = Flask(__name__)
CORS(app)


with app.app_context():
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")

# רישום Blueprints
app.register_blueprint(member_bp, url_prefix='/members')
app.register_blueprint(class_bp, url_prefix='/classes')
app.register_blueprint(subscription_bp, url_prefix='/subscriptions')


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not Found", "message": "The requested URL was not found"}), HTTPStatus.NOT_FOUND

@app.errorhandler(Exception)
def handle_exception(e):
    return jsonify({"error": "Internal Server Error", "message": str(e)}), HTTPStatus.INTERNAL_SERVER_ERROR

@app.route('/')
def home():
    return jsonify({
        "status": "Online",
        "message": "Welcome to FitTrack API",
        "version": "1.0.0"
    }), HTTPStatus.OK

if __name__ == "__main__":
    app.run(debug=True, port=5000)