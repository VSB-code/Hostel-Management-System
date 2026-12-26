from flask import Flask, jsonify, request, send_from_directory, render_template
from config import Config
from models.db import DatabaseUnavailableError
from routes import register_blueprints
from mysql.connector import Error as MySQLError

def create_app():
    """Application Factory Pattern"""
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = Config.SECRET_KEY

    @app.route('/favicon.ico')
    def favicon():
        return send_from_directory(app.static_folder, 'favicon.svg',
                                   mimetype='image/svg+xml')

    @app.errorhandler(MySQLError)
    @app.errorhandler(DatabaseUnavailableError)
    def handle_database_unavailable(error):
        app.logger.error("Database unavailable: %s", error)
        message = "The database is temporarily unavailable. Check the database settings and try again."
        if request.path.startswith('/api/'):
            return jsonify({"success": False, "error": message}), 503
        return render_template("service_unavailable.html"), 503
    
    # Register all blueprints (routes)
    register_blueprints(app)
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=Config.DEBUG)
