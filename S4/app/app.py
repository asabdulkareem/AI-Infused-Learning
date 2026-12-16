from S4.app.pdf_index import build_index
from S4.app.pdf_chat import ask
# pip install langchain langchain-openai langchain-chroma langchain-huggingface \
#             langchain-community pypdf sentence-transformers gradio python-dotenv

import gradio as gr

state = {"db": None}

def upload(pdf):
    state["db"], state["bm25"] = build_index(pdf.name)
    return " PDF indexed! Ask me anything about it."

def chat(message, history):
    if state["db"] is None:
        return "Please upload the pdf"
    return ask(state["db"], state["bm25"], message)

with gr.Blocks(title="Chat with your PDF") as demo:
    gr.Markdown(" Chat with your PDF Powered by RAG)")
    pdf = gr.File(label = "Upload a PDF", file_types=[".pdf"])
    status = gr.Markdown()
    pdf.upload(upload, inputs=pdf, outputs=status)
    gr.ChatInterface(fn=chat)

demo.launch();               # share=True → public link!