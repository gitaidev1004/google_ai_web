import os
import tempfile
import base64
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import google.generativeai as genai
from face_analyzer import analyze_face
from face_generator import generate_aged_face

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/transform", methods=["POST"])
def transform():
    try:
        if "image" not in request.files:
            return jsonify({"error": "이미지를 업로드해주세요."}), 400

        file = request.files["image"]
        target_age = int(request.form.get("age", 30))

        if not (0 <= target_age <= 100):
            return jsonify({"error": "나이는 0~100 사이여야 합니다."}), 400

        with tempfile.TemporaryDirectory() as tmpdir:
            # 이미지 저장
            img_path = os.path.join(tmpdir,
                                    secure_filename(file.filename))
            file.save(img_path)

            # 1단계: 얼굴 분석
            print("1단계: 얼굴 분석 중...")
            face_info = analyze_face(img_path)
            print(f"분석 결과: {face_info}")

            # 2단계: 나이 변환 이미지 생성
            print(f"2단계: {target_age}세 이미지 생성 중...")
            out_path = os.path.join(tmpdir, "output.png")
            generate_aged_face(face_info, target_age, out_path)

            # base64로 인코딩하여 반환
            with open(out_path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode("utf-8")

        return jsonify({
            "success": True,
            "image": f"data:image/png;base64,{img_b64}",
            "face_info": face_info,
            "target_age": target_age,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
