import os
from flask import Flask, jsonify, send_from_directory
from config import Config
from extensions import db, bcrypt, jwt, cors

# Resolve the frontend folder (one level up from backend/)
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')
FRONTEND_DIR = os.path.abspath(FRONTEND_DIR)


def create_app():
    app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
    app.config.from_object(Config)

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

    from routes.auth import auth_bp
    from routes.portfolio import portfolio_bp
    from routes.booking import booking_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(portfolio_bp, url_prefix='/api')
    app.register_blueprint(booking_bp, url_prefix='/api')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    # ── Serve frontend HTML pages ──────────────────────────────
    @app.route('/')
    def index():
        return send_from_directory(FRONTEND_DIR, 'index.html')

    @app.route('/<path:filename>')
    def frontend(filename):
        # API routes are handled above — only serve frontend files here
        filepath = os.path.join(FRONTEND_DIR, filename)
        if os.path.isfile(filepath):
            return send_from_directory(FRONTEND_DIR, filename)
        # Fall back to index.html for unknown paths (SPA-style)
        return send_from_directory(FRONTEND_DIR, 'index.html')

    # ── Error handlers ─────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'error': 'Internal server error'}), 500

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired', 'code': 'token_expired'}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({'error': 'Invalid token', 'code': 'invalid_token'}), 401

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({'error': 'Authentication required', 'code': 'missing_token'}), 401

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f'\n  LensCraft running at → http://127.0.0.1:{port}\n')
    app.run(debug=True, host='0.0.0.0', port=port)
