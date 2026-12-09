import os
import requests
import streamlit as st

OLLAMA = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL = os.getenv("MODEL", "llama3.2:1b")
# Amélioration A : prompt système configurable depuis docker-compose.yml
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Tu es un assistant de révision pour étudiants. Réponds en français, de façon concise.",
)

st.title("Mon assistant IA")

if "msgs" not in st.session_state:
    st.session_state.msgs = []

for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])


def ask_ollama(history):
    """Appelle Ollama et renvoie (réponse, erreur). Une seule des deux vaut None."""
    # A : le message system est ajouté au moment de l'appel, pas stocké dans l'historique
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    try:
        r = requests.post(
            f"{OLLAMA}/api/chat",
            json={"model": MODEL, "messages": messages, "stream": False},
            timeout=300,
        )
    # Amélioration E : erreurs gérées proprement
    except requests.exceptions.ConnectionError:
        return None, (
            f"Impossible de joindre le serveur Ollama ({OLLAMA}). "
            "Vérifiez qu'il tourne : `docker compose start ollama`."
        )
    except requests.exceptions.Timeout:
        return None, "Ollama n'a pas répondu à temps. Réessayez dans un instant."

    data = r.json() if r.content else {}
    if r.status_code == 404 or "not found" in data.get("error", ""):
        return None, (
            f"Le modèle `{MODEL}` n'est pas téléchargé. "
            f"Lancez : `docker compose exec ollama ollama pull {MODEL}`"
        )
    if "error" in data or "message" not in data:
        return None, f"Erreur renvoyée par Ollama : {data.get('error', r.text)}"
    return data["message"]["content"], None


if prompt := st.chat_input("Posez votre question"):
    st.session_state.msgs.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    with st.spinner("Réflexion..."):
        answer, error = ask_ollama(st.session_state.msgs)

    if error:
        # On retire la question pour ne pas envoyer un historique incomplet au prochain essai
        st.session_state.msgs.pop()
        st.chat_message("assistant").error(error)
    else:
        st.session_state.msgs.append({"role": "assistant", "content": answer})
        st.chat_message("assistant").write(answer)
