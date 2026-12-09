# Assistant IA local avec Docker Compose

Chatbot qui tourne entièrement sur la machine, sans clé API :

- **ollama** : serveur qui exécute le modèle de langage `llama3.2:1b`, stocké dans le volume `ollama-data` ;
- **web** : interface de chat Streamlit qui interroge l'API d'Ollama.

## Lancer le projet

```bash
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:1b
```

Ouvrir ensuite l'interface : <http://localhost:8501>

## Arrêter

```bash
docker compose down      # garde le modèle (volume conservé)
docker compose down -v   # supprime aussi le modèle
```
