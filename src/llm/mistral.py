from langchain_mistralai import ChatMistralAI

from src.core.settings import settings

llm = ChatMistralAI(
    api_key=settings.mistral_api_key,
    model="mistral-large-latest",
    temperature=0.2,
    max_tokens=1000,
    max_retries=3,
    stream=True,
    )




