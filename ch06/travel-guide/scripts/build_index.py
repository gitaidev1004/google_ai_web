import os
from pathlib import Path
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

load_dotenv()

VECTORSTORE_DIR = "../vectorstore"
DATA_DIR = "../data/processed"


def load_documents() -> list[dict]:
    """처리된 여행 정보 문서를 로드합니다."""
    docs = []
    for path in Path(DATA_DIR).glob("*.txt"):
        text = path.read_text(encoding="utf-8")
        docs.append({
            "content": text,
            "source": path.name,
            "location": path.stem.replace("_", " ")
        })
    print(f"{len(docs)}개 문서 로드 완료")
    return docs


def build_vectorstore(docs: list[dict]) -> None:
    """문서를 청킹하고 벡터 저장소를 구축합니다."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        length_function=len,
    )

    texts, metadatas = [], []
    for doc in docs:
        chunks = splitter.split_text(doc["content"])
        texts.extend(chunks)
        metadatas.extend([
            {"source": doc["source"],
             "location": doc["location"]}
            for _ in chunks
        ])

    print(f"총 {len(texts)}개 청크 생성")

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )

    vectorstore = Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas,
        persist_directory=VECTORSTORE_DIR,
    )
    print(f"벡터 저장소 구축 완료: {VECTORSTORE_DIR}")


if __name__ == "__main__":
    docs = load_documents()
    if not docs:
        print("⚠️  data/processed/ 폴더에 .txt 여행 정보 파일을 추가한 후 실행하세요.")
    else:
        build_vectorstore(docs)
