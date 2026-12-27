
from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse

from detector import analyze_website, normalize_url, is_public_url


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json(silent=True) or {}

        url = normalize_url(data.get("url", ""))

        if not url:
            return jsonify({
                "success": False,
                "error": "Please enter a website URL."
            }), 400

        if len(url) > 2048:
            return jsonify({
                "success": False,
                "error": "URL is too long."
            }), 400

        if not is_public_url(url):
            return jsonify({
                "success": False,
                "error": (
                    "Please enter a valid public website URL. "
                    "Private and local addresses are not allowed."
                )
            }), 400

        result = analyze_website(url)

        return jsonify({
            "success": True,
            "result": result
        }), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("Website analysis failed")

        return jsonify({
            "success": False,
            "error": (
                "An unexpected error occurred while analysing "
                "the website. Please try again."
            )
        }), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "error": "Request is too large."
    }), 413


@app.errorhandler(404)
def page_not_found(error):
    return jsonify({
        "success": False,
        "error": "Requested page was not found."
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        "success": False,
        "error": "This request method is not allowed."
    }), 405


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )
