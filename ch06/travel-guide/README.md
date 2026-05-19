# 멀티모달 여행 가이드 AI

Vision + RAG 기반 여행 가이드 애플리케이션입니다.

## 설치 및 실행

```bash
pip install -r requirements.txt

# 1. 여행 정보 문서를 data/processed/ 폴더에 .txt 파일로 추가

# 2. 벡터 인덱스 구축 (최초 1회)
cd scripts
python build_index.py
cd ..

# 3. 서버 실행
python app.py
# → http://localhost:5003
```

## 여행 데이터 추가 방법
`data/processed/` 폴더에 `도시명_여행가이드.txt` 형식으로 텍스트 파일을 추가한 후
`build_index.py`를 다시 실행하세요.
