import streamlit as st
from time import time
import requests
import json
from datetime import datetime

USER = "🧑"
AI = "🧠"
OLLAMA_MODEL = "llama3:8b-instruct-q5_1"

# Inizializza session state per le chat salvate
if "saved_chats" not in st.session_state:
    st.session_state.saved_chats = []

with st.sidebar:
    st.title("rainblow:[PROBLLAMATICO]")
    st.divider()
    st.caption("By Ludovica")
    st.divider()
    st.image(r"C:\Users\LudovicaIgnatiaDiCia\Documents\Data_Visualization_Advanced\01_ITS_Rizzoli_basic_chatbot_interface\2024-03-02_ollama.png")
    
    # Pulsante per salvare la chat
    if st.button("💾 Salva Chat", type="primary", use_container_width=True):
        if st.session_state.messages:
            chat_dict = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "messages": st.session_state.messages.copy(),
                "message_count": len(st.session_state.messages)
            }
            st.session_state.saved_chats.append(chat_dict)
            st.success(f"✅ Chat salvata! ({len(st.session_state.saved_chats)} chat totali)")
        else:
            st.warning("⚠️ Nessuna chat da salvare!")
    
    # Pulsante per cancellare la chat corrente
    if st.button("🗑️ Cancella Chat", type="secondary", use_container_width=True):
        st.session_state.messages = []
        st.success("✅ Chat cancellata!")
        st.rerun()
    
    st.divider()
    
    # Mostra le chat salvate
    if st.session_state.saved_chats:
        st.subheader(f"📚 Chat Salvate ({len(st.session_state.saved_chats)})")
        for i, chat in enumerate(st.session_state.saved_chats):
            with st.expander(f"Chat {i+1} - {chat['timestamp']}"):
                st.write(f"**Messaggi:** {chat['message_count']}")
                if st.button(f"Carica", key=f"load_{i}"):
                    st.session_state.messages = chat['messages'].copy()
                    st.rerun()

st.title("DEMO OLLAMA")

# Imposta modello di default (Ollama)
if "ollama_model" not in st.session_state:
    st.session_state["ollama_model"] = OLLAMA_MODEL

# Inizializza la lista dei messaggi
if "messages" not in st.session_state:
    st.session_state.messages = []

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

# Mostra tutti i messaggi nella chat
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Input dell'utente
prompt = st.chat_input("Enter your prompt here...")

if prompt:
    # Aggiungi il messaggio dell'utente alla chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Mostra il messaggio dell'utente
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Genera e mostra la risposta dell'AI con streaming e spinner
    with st.chat_message("assistant"):
        with st.spinner("🤔 Sto pensando..."):
            response = st.write_stream(stream_ollama(prompt))
    
    # Salva la risposta completa nella session state
    st.session_state.messages.append({"role": "assistant", "content": response})