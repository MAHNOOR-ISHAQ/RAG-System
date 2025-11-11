import requests

def ask_llama(prompt):
    """Send a prompt to the local Ollama TinyLlama model."""
    try:
        response = requests.post(
            'http://ollama:11434/api/generate',
            json={
                'model': 'tinyllama',   
                'prompt': prompt,
                'stream': False,
                'options': {'temperature': 0.1, 'max_tokens': 200}
            }
        )
        response.raise_for_status()
        data = response.json()

        return data.get('response', "Ollama returned unexpected response.")
    except Exception as e:
        return f"Ollama not running - start with: ollama run tinyllama\nError: {e}"
