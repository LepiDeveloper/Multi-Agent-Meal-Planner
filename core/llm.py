import ollama


class OllamaLLM:
    def __init__(self, model="llama3.1:8b", host="http://localhost:11434"):
        self.model = model
        self.host = host

    def chat(self, messages):
        response = ollama.chat(
            model=self.model,
            messages=messages,
        )["message"]["content"]

        # Normalize formatting
        return response.replace("\\n", "\n").strip('"')

    def generate(self, prompt):
        response = ollama.generate(
            model=self.model,
            prompt=prompt,
        )["response"]

        # Normalize formatting
        return response.replace("\\n", "\n").strip('"')
