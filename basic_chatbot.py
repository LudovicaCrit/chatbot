import streamlit as st
from time import time
import requests
import json

USER_AVATAR = "🧑"
AI_AVATAR = "🧠"
OLLAMA_MODEL = "llama3:8b-instruct-q5_1"

with st.sidebar:
    st.title("Prova")
    st.divider()
    st.caption("By Ludovica")

st.title("Main Page Title")

prompt = st.chat_input("Enter your prompt here...")

# Imposta modello di default (Ollama)
if "ollama_model" not in st.session_state:
    st.session_state["ollama_model"] = OLLAMA_MODEL

# ---- STREAMING con Ollama ----
def stream_ollama(prompt, model=OLLAMA_MODEL, timeout=300):
    """
    Generatore che restituisce chunk di testo dallo stream di Ollama.
    """
    url = "http://localhost:11434/api/generate"
    payload = {"model": model, 
               "prompt": prompt, 
               "stream": True}
    try:
        with requests.post(url, json=payload, stream=True, timeout=timeout) as r:
            r.raise_for_status()
            for line in r.iter_lines(decode_unicode=True):
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "response" in obj and obj["response"]:
                    yield obj["response"]
                if obj.get("done"):
                    break
    except requests.RequestException as e:
        yield f"\n\n❌ Errore di streaming da Ollama: {e}"

# {"role": "user", "avatar": USER_AVATAR, "message": prompt}
if "message" not in st.session.state:
    st.session_state.messages = {}

if prompt := st.chat_input("Scrivi un messaggio..."):
    st.session_state.message.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(prompt)
    
    with st.chat_message("assistant", avatar=AI_AVATAR):
        with st.spinner("Sto pensando..."): 
            placeholder = st.empty()
            buffer = ""
            for chunck in stream_ollama(prompt, st.session_state["ollama_model"]):
                buffer += chunck