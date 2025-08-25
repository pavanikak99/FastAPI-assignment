from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.vector_store import retrieve_context
from app.services.llm_service import answer_with_openai
from app.utils.db import get_db_connection

router = APIRouter()

class RunPayload(BaseModel):
    query: str
    use_kb: bool = True
    custom_prompt: str | None = None

@router.get("/test-db")
def test_db():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM workflows;")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return {"workflows": rows}
    except Exception as e:
        return {"error": str(e)}

@router.post("/run")
def run_workflow(payload: RunPayload):
    context_text = ""
    if payload.use_kb:
        hits = retrieve_context(payload.query, top_k=4)
        context_text = "\n\n".join([h["text"] for h in hits])

    base_prompt = f"Answer the user question.\n\nQuestion:\n{payload.query}"
    if context_text:
        base_prompt += f"\n\nContext (use if relevant):\n{context_text}"
    if payload.custom_prompt:
        base_prompt = payload.custom_prompt + "\n\n" + base_prompt

    answer = answer_with_openai(base_prompt)

    # store chat log
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO chat_logs (workflow_id, user_query, llm_response) VALUES (%s, %s, %s) RETURNING id;",
        (None, payload.query, answer)
    )
    chat_id = cur.fetchone()["id"]
    conn.commit()
    cur.close()
    conn.close()

    return {"answer": answer, "chat_id": chat_id}
