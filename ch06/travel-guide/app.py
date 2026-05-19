import os, tempfile
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import google.generativeai as genai
from vision_analyzer import identify_location
from rag_engine import TravelRAGEngine

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

app = Flask(__name__)
rag = TravelRAGEngine()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze-image", methods=["POST"])
def analyze_image():
    """사진으로 장소를 인식하고 RAG 기반 정보를 제공합니다."""
    try:
        file = request.files.get("image")
        if not file:
            return jsonify({"error": "이미지를 업로드하세요."}), 400

        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir,
                                    secure_filename(file.filename))
            file.save(img_path)

            # 이미지로 장소 인식
            location_info = identify_location(img_path)

        # 인식된 장소로 RAG 질의
        query = (
            f"{location_info['search_query']}에 대해 "
            "역사, 볼거리, 맛집, 교통편을 안내해줘"
        )
        rag_result = rag.ask(query)

        return jsonify({
            "success": True,
            "location": location_info,
            "guide": rag_result["answer"],
            "sources": rag_result["sources"],
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/ask", methods=["POST"])
def ask():
    """텍스트 질문에 RAG 기반으로 답변합니다."""
    data = request.json
    question = data.get("question", "")
    if not question:
        return jsonify({"error": "질문을 입력하세요."}), 400

    result = rag.ask(question)
    return jsonify({"success": True, **result})


if __name__ == "__main__":
    app.run(debug=True, port=5003)
