import os, tempfile, base64, json
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import google.generativeai as genai
from food_analyzer import analyze_food
from health_advisor import get_health_advice

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        if "image" not in request.files:
            return jsonify({"error": "이미지를 업로드하세요."}), 400

        file = request.files["image"]
        user_profile = json.loads(
            request.form.get("profile", "{}")
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir,
                                    secure_filename(file.filename))
            file.save(img_path)

            # 음식 분석
            nutrition = analyze_food(img_path)

            # 건강 조언 생성
            advice = get_health_advice(nutrition, user_profile)

        return jsonify({
            "success": True,
            "nutrition": nutrition,
            "advice": advice,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5002)
