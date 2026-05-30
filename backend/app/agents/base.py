from ..core.llm import get_llm

class BaseAgent:
    def __init__(self, name, system_prompt, role=None):
        self.name = name
        self.role = role or name
        self.system_prompt = system_prompt
        self.llm = get_llm()

    def run(self, prompt):
        response = self.llm.invoke(prompt)
        return response.content