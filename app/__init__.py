"""Bench & Bolt repair queue: Flask app factory."""

import os

from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["DATABASE"] = os.path.join(app.instance_path, "repairs.sqlite")
    if test_config:
        app.config.update(test_config)
    from . import db, intake, queue

    db.init_db(app)
    app.register_blueprint(intake.bp)
    app.register_blueprint(queue.bp)
    return app
