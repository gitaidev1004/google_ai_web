from flask import Flask, request, send_file, jsonify, render_template
from werkzeug.utils import secure_filename
import os
import tempfile
from veo_animate import animate_image

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10MB 제한
ALLOWED_EXT = {"jpg", "jpeg", "png", "webp"}


def allowed_file(filename: str) -> bool:
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/animate", methods=["POST"])
def animate():
    if "image" not in request.files:
        return jsonify({"error": "이미지 파일이 없습니다."}), 400

    file = request.files["image"]
    prompt = request.form.get("prompt", "")
    duration = int(request.form.get("duration", 5))

    if not allowed_file(file.filename):
        return jsonify({"error": "지원하지 않는 파일 형식입니다."}), 400

    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir,
                                secure_filename(file.filename))
        file.save(img_path)

        video_path = animate_image(img_path, prompt, duration)
        return send_file(video_path,
                         mimetype="video/mp4",
                         as_attachment=True,
                         download_name="animated_output.mp4")


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
