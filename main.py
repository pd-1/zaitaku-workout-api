from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
import os

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

class ExerciseAdvice(BaseModel):
    advice: str
    exercise_name: str
    exercise_method: str
    exercise_time: str
    youtube_search_keyword: str
    youtube_url: str | None

@app.get("/")
def health_check():
    return {"status": "ok"}

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat(request: ChatRequest):

    prompt = f"""
    あなたは在宅ワーク専門のフィットネスコーチです。

    ユーザーの悩み:
    {request.message}

    以下を返してください。

    - advice: 悩みに対するアドバイス
    - exercise_name: 運動名
    - exercise_method: 運動方法
    - exercise_time: 推奨時間
    - youtube_search_keyword: YouTube検索用キーワード
    - youtube_url: 実在する動画URL（見つからない場合はnull）
    """

    response = client.responses.create(
        model="gpt-5-mini",
        tools=[{"type": "web_search"}],
        input=prompt,
        text_format=ExerciseAdvice
    )

    result = response.output_parsed

    return result.model_dump()