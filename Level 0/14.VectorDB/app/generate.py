from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

from app.retrieve import retrieve_documents

llm =  ChatOllama(
    model="gemma3:1b",
    temperature =0
)

prompt  = ChatPromptTemplate.from_template("""
You are a helpful technical assistant.

Answer the question using only the context below.
If the answer is not available in the context, say that
you do not have enough information.

Context:
{context}

Question:
{question}
""")

def ask_question(question:str):
    documents = retrieve_documents(question, k=3)
    if not documents:
        return {
            "answer" : "I could not find relevant information in the documents",
            "sources" :[]
        }

    context = "\n\n".join(
        document.page_content for document in documents
    )

    messages = prompt.format_messages(
        context = context,
        question = question
    )

    response = llm.invoke(messages)

    sources = [
        {
            "source" : document.metadata.get("source"),
            "page" : document.metadata.get("page")
        }
        for document in documents
    ]

    return {
        "answer" : response.content,
        "sources" : sources
    }


if __name__ == "__main__":
    question = input("Ask a question about you documents : ")
    result = ask_question(question)

    print("\nAnswer:")
    print(result["answer"])

    print("\nSources :")
    for source in result["sources"]:
        print(source)