from flask import Flask
from config import Config
from extensions import db, login_manager

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    from routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from routes.dashboard import bp as dashboard_bp
    app.register_blueprint(dashboard_bp)

    from routes.categories import bp as categories_bp
    app.register_blueprint(categories_bp)

    from routes.suppliers import bp as suppliers_bp
    app.register_blueprint(suppliers_bp)

    from routes.products import bp as products_bp
    app.register_blueprint(products_bp)

    from routes.orders import bp as orders_bp
    app.register_blueprint(orders_bp)

    from routes.reports import bp as reports_bp
    app.register_blueprint(reports_bp)

    @app.cli.command("init-db")
    def init_db():
        """Creates database tables and initial admin user."""
        import models
        db.create_all()
        if models.User.query.filter_by(username='admin').first() is None:
            admin = models.User(username='admin', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Database initialized with admin user.")

    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('auth.login'))

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
