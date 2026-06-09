"""Pomodoro Timer Flask application entrypoint."""

from flask import Flask

from routes.timer_routes import bp as timer_bp


def create_app() -> Flask:
	"""Create and configure Flask app."""
	app = Flask(__name__)
	app.register_blueprint(timer_bp)

	@app.errorhandler(404)
	def not_found(_error):
		return {"error": "not found"}, 404

	@app.errorhandler(500)
	def server_error(_error):
		return {"error": "internal server error"}, 500

	return app


app = create_app()


if __name__ == "__main__":
	app.run(debug=True)
