from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import workflow
from app.routers.documents import router as documents_router
from app.core.config import Settings
from app.utils.db import get_db_connection


settings = Settings()

app = FastAPI(title="No-Code Workflow Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workflow.router, prefix="/workflow")
app.include_router(documents_router,prefix="/documents")

@app.get("/")
def root():
    return {"message": "Backend is running!"}

@app.get("/db-test")
def db_test():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        result = cur.fetchone()
        cur.close()
        conn.close()
        return {"db_connection": result}
    except Exception as e:
        return {"error": str(e)}
