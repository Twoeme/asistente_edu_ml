from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from .config import DATA_DIR, GEMINI_API_KEY, GEMINI_MODEL


class KnowledgeBase:
    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir or DATA_DIR
        self._retriever = None
        self._answer_chain = None

    def _load_pdf_documents(self) -> list[Document]:
        documents: list[Document] = []
        for pdf_path in self.data_dir.glob("*.pdf"):
            reader = PdfReader(str(pdf_path))
            for page_number, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                if text.strip():
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={"source": str(pdf_path.name), "page": page_number, "type": "pdf"},
                        )
                    )
        return documents

    def _load_csv_documents(self) -> list[Document]:
        documents: list[Document] = []
        for csv_path in self.data_dir.glob("*.csv"):
            with csv_path.open("r", encoding="utf-8", newline="") as handler:
                reader = csv.DictReader(handler)
                for row_number, row in enumerate(reader, start=1):
                    row_text = " | ".join([f"{column}: {value}" for column, value in row.items()])
                    if row_text.strip():
                        documents.append(
                            Document(
                                page_content=row_text,
                                metadata={"source": str(csv_path.name), "row": row_number, "type": "csv"},
                            )
                        )
        return documents

    def _build_retriever(self) -> None:
        all_docs = self._load_pdf_documents() + self._load_csv_documents()
        if not all_docs:
            raise ValueError(
                f"No se encontraron documentos PDF/CSV en '{self.data_dir}'. "
                "Agrega archivos de conocimiento para usar el RAG."
            )

        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=60)
        chunks = splitter.split_documents(all_docs)

        embeddings = GoogleGenerativeAIEmbeddings(
            api_key=GEMINI_API_KEY,
            model="gemini-embedding-2",
        )
        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            collection_name="microgrades_rag_documentos",
        )
        self._retriever = vectorstore.as_retriever(
            search_type="similarity_score_threshold",
            search_kwargs={"score_threshold": 0.3, "k": 4},
        )

    def _build_answer_chain(self) -> None:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    (
                        "Eres un asistente tecnico-pedagogico. Responde solamente con base en el contexto. "
                        "Si algo no aparece en el contexto, indicalo explicitamente."
                    ),
                ),
                ("human", "Pregunta: {question}\n\nContexto:\n{context}"),
            ]
        )
        llm = ChatGoogleGenerativeAI(api_key=GEMINI_API_KEY, model=GEMINI_MODEL)
        self._answer_chain = prompt | llm | StrOutputParser()

    def _ensure_ready(self) -> None:
        if self._retriever is None:
            self._build_retriever()
        if self._answer_chain is None:
            self._build_answer_chain()

    def ask(self, question: str) -> dict[str, Any]:
        self._ensure_ready()
        relevant_docs = self._retriever.invoke(question)
        if not relevant_docs:
            return {
                "en_rag": False,
                "respuesta": "No se encontro evidencia documental para esta pregunta.",
                "citacion": [],
            }

        context = "\n\n".join(
            [
                (
                    f"Fuente: {doc.metadata.get('source', 'desconocido')} | "
                    f"Pagina/Fila: {doc.metadata.get('page', doc.metadata.get('row', '?'))}\n"
                    f"{doc.page_content}"
                )
                for doc in relevant_docs
            ]
        )

        answer = self._answer_chain.invoke({"question": question, "context": context})
        citations = list(dict.fromkeys([doc.metadata.get("source", "desconocido") for doc in relevant_docs]))
        return {"en_rag": True, "respuesta": answer, "citacion": citations}

