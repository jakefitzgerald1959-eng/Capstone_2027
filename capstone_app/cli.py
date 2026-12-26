import click
from werkzeug.security import generate_password_hash

from capstone_app.extensions import db
from capstone_app.models import User


def register_cli(app):
    @app.cli.command("create-admin")
    @click.option("--email", required=True, help="Admin email address")
    @click.option("--password", required=True, help="Initial password for new admin user")
    def create_admin(email, password):
        normalized = email.strip().lower()
        user = User.query.filter_by(email=normalized).first()
        if user is None:
            user = User(
                email=normalized,
                password_hash=generate_password_hash(password),
                role="admin",
            )
            db.session.add(user)
            action = "Created"
        else:
            user.role = "admin"
            action = "Promoted"
        db.session.commit()
        click.echo(f"{action} admin: {user.email} (id={user.id}, role={user.role})")
