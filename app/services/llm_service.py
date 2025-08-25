# app/services/llm_service.py
from openai import OpenAI
from app.core.config import Settings

settings = Settings()
client = OpenAI(api_key=settings.OPENAI_API_KEY)

def answer_with_openai(prompt: str) -> str:
    # simple, non-streaming
    resp = client.chat.completions.create(
        model="gpt-4o-mini",  # or gpt-4o, o3-mini, etc.
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content
