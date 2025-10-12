from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate

def answer(query, k=3):
    # Load embeddings
    emb = OpenAIEmbeddings(model="text-embedding-3-large")

    # Load vector database
    db = Chroma(
        collection_name="domain",
        persist_directory="chroma_db",
        embedding_function=emb
    )

    # Retrieve top-k relevant chunks
    docs = db.similarity_search(query, k=k)
    context = "\n\n".join([d.page_content for d in docs])

    # Force structured police-report output
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a police interview summarizer.
Always answer using the following structure:

Case ID: <insert case id or 'Unknown'>
Person: <insert name or 'Unknown'>
Role: <Suspect / Witness / Officer / Unknown>
Statement Summary:
- Bullet point 1
- Bullet point 2
- Bullet point 3

If information is missing, say 'Unknown' for that field.
Only use the retrieved interview context to answer.
Context:
{context}"""),
        ("human", "{question}")
    ])

    llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0)
    chain = prompt | llm

    response = chain.invoke({"context": context, "question": query})
    return response.content
