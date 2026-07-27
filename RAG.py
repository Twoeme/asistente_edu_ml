from pathlib import Path
from typing import Any, Dict
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from my_keys import GEMINI_API_KEY
from my_models import GEMINI_FLASH


docs = []
pdf_dir = Path("datos")

for pdf_path in pdf_dir.glob("*.pdf"):
    try:
        reader = PdfReader(str(pdf_path))
        loaded_pages = 0

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            docs.append(
                Document(
                    page_content=text,
                    metadata={"source": str(pdf_path), "page": page_number},
                )
            )
            loaded_pages += 1

        print(f"Loaded {loaded_pages} pages from {pdf_path.name}")
    except Exception as e:
        print(f"Error loading {pdf_path}: {e}")


splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)
docs = splitter.split_documents(docs)

for doc in docs:
    print(f"Chunk: {doc.page_content[:100]}... (Source: {doc.metadata['source']}, Page: {doc.metadata['page']})")

modelo_embeddings = GoogleGenerativeAIEmbeddings(
    api_key=GEMINI_API_KEY,
    model="gemini-embedding-2"
)
vectorstore = Chroma.from_documents(
    documents=docs,
    embedding=modelo_embeddings,
    collection_name="rag_documentos",
)
retriever = vectorstore.as_retriever(
    search_type="similarity_score_threshold", 
    search_kwargs={"score_threshold": 0.3, "k": 4}
    )

prompt_rag = ChatPromptTemplate.from_messages(
    [
        ("system", "Eres un asistente útil que responde preguntas basadas en la información proporcionada."),
        ("human", "Pregunta: {question}\n\nInformación relevante:\n{context}")
    ]
)
llm_rag = ChatGoogleGenerativeAI(
    api_key=GEMINI_API_KEY,
    model=GEMINI_FLASH
)
cadena_rag = prompt_rag | llm_rag | StrOutputParser()


def busqueda_de_respuesta_RAG(pregunta) -> Dict[str, Any]:
    docs_relevantes = retriever.invoke(pregunta)

    if not docs_relevantes:
        return {
            "respuesta": "No se encontraron documentos relevantes para la pregunta proporcionada.",
            "citacion": [],
            "documentos_citados": []
            ,"en_rag": False,
            "origen": "fuera_del_rag"
        }

    contexto = "\n\n".join(
        [
            f"Fuente: {doc.metadata.get('source', 'desconocido')} (pagina {doc.metadata.get('page', '?')})\n{doc.page_content}"
            for doc in docs_relevantes
        ]
    )

    respuesta = cadena_rag.invoke({
        "question": pregunta,
        "context": contexto,
    })

    return {
        "respuesta": respuesta,
        "citacion": [doc.metadata.get("source", "desconocido") for doc in docs_relevantes],
        "documentos_citados": docs_relevantes,
        "en_rag": True,
        "origen": "rag"
    }
