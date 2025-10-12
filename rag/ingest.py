from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma



def ingest_text(text, metadata=None):
    """Ingest a single transcript string into Chroma"""
    emb = OpenAIEmbeddings(model="text-embedding-3-large")
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

    chunks = splitter.split_text(text)
    metas = [metadata or {} for _ in chunks]

    db = Chroma(
        collection_name="domain",
        embedding_function=emb,
        persist_directory="chroma_db"
    )
    db.add_texts(chunks, metadatas=metas)
    return len(chunks)


def ingest():
    splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
    emb = OpenAIEmbeddings(model="text-embedding-3-large")

    texts, metas = [], []
    for p in Path("data/processed").glob("*.txt"):
        content = p.read_text(encoding="utf-8")
        texts.append(content)
        metas.append({"source": p.name})

    # ✅ persist_directory ensures DB is saved
    db = Chroma.from_texts(
        texts=texts,
        embedding=emb,
        metadatas=metas,
        collection_name="domain",
        persist_directory="chroma_db"
    )
    db.persist()
    print(f"Ingested {len(texts)} chunks into chroma_db/")

if __name__ == "__main__":
    ingest()
