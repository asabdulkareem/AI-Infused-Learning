from common.helper import MODEL, OPENROUTER_API_KEY
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2")
model = ChatOpenAI(model=MODEL, base_url="https://openrouter.ai/api/v1", api_key=OPENROUTER_API_KEY, temperature=0)

prompt = ChatPromptTemplate.from_template("""
You are a helpful PDF assistant. Answer the question using ONLY the context below.
If the context doesn't contain the answer, say "I couldn't find that in the document."
After your answer, list the page numbers you used as: Sources: page X, page Y.

Context:
{context}

Question: {question}
""")

chain = prompt | model

def ask(db, bm25, question, top_k = 3):
    candidates = hybrid_search(db, bm25, question, k=25)
    pairs=[(question,c.page_content) for c in candidates]
    scores = reranker.predict(pairs)
    docs = [c for _,c in sorted(zip(scores, candidates), key=lambda pair: pair[0], reverse=True)[:top_k]]
    content = "\n\n".join(d.page_content for d in docs)
    return chain.invoke({"context": content, "question": question}).content

def hybrid_search(db, bm25, question, k= 25):
    vector_hits = db.similarity_search(question, k = k)
    keyword_hits = bm25.invoke(question)
    return rrf_merge([vector_hits, keyword_hits])

def rrf_merge(result_lists, k=60):
    scores, docs = {}, {}
    for results in result_lists:
        for rank, doc in enumerate(results, start=1):
            key = (doc.metadata.get("page"), doc.page_content)
            scores[key] = scores.get(key, 0) + 1 / (k + rank)
            docs[key] = doc
    ranked = sorted(scores, key=lambda key: scores[key], reverse=True)
    return [docs[key] for key in ranked]
