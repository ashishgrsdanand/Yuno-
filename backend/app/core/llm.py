from .config import GROQ_API_KEY, GROQ_MODEL_NAME

try:
    from langchain_groq import ChatGroq
except ImportError:
    ChatGroq = None

class LocalLLM:
    def __init__(self, model_name="distilgpt2"):
        from transformers import pipeline

        self.pipeline = pipeline(
            "text-generation",
            model=model_name,
            max_new_tokens=100,
            temperature=0.7,
            top_p=0.95,
        )

    def invoke(self, prompt):
        output = self.pipeline(prompt)[0]["generated_text"]
        return type("Response", (), {"content": output})


def get_llm():
    if ChatGroq is not None and GROQ_API_KEY and GROQ_MODEL_NAME:
        try:
            return ChatGroq(
                model_name=GROQ_MODEL_NAME,
                temperature=0,
                groq_api_key=GROQ_API_KEY,
            )
        except Exception as exc:
            print("Groq initialization failed, falling back to local LLM:", exc)
    else:
        if not ChatGroq:
            print("langchain_groq not installed; using local fallback LLM.")
        elif not GROQ_API_KEY or not GROQ_MODEL_NAME:
            print("GROQ_API_KEY or GROQ_MODEL_NAME not configured; using local fallback LLM.")

    print("Using local fallback LLM for workflow execution.")
    return LocalLLM()