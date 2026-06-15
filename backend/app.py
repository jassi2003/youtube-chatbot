from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from ytTransScriptGen import ask_video

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel):
    videoId: str
    question: str

@app.post("/ask")
async def ask(query: Query):

    answer = ask_video(
        query.videoId,
        query.question
    )

    return {
        "answer": answer
    }