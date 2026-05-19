import os
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI,
)
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

VECTORSTORE_DIR = "vectorstore"

TRAVEL_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""
당신은 친절하고 박식한 여행 가이드 AI입니다.
아래 제공된 여행 정보를 참고하여 질문에 답변하세요.
정보에 없는 내용은 추측하지 말고 "정확한 정보를 찾지 못했습니다"라고 안내하세요.

[참고 여행 정보]
{context}

[질문]
{question}

[답변] (한국어로 친절하게, 구체적인 정보 포함):
"""
)


class TravelRAGEngine:
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        self.vectorstore = Chroma(
            persist_directory=VECTORSTORE_DIR,
            embedding_function=self.embeddings,
        )
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-pro",
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0.3,
        )
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(
                search_kwargs={"k": 5}
            ),
            chain_type_kwargs={"prompt": TRAVEL_PROMPT},
            return_source_documents=True,
        )

    def ask(self, question: str) -> dict:
        """RAG 기반으로 여행 질문에 답변합니다."""
        result = self.qa_chain({"query": question})
        sources = list({
            doc.metadata.get("location", "알 수 없음")
            for doc in result["source_documents"]
        })
        return {
            "answer": result["result"],
            "sources": sources,
        }
