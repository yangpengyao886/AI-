from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# DeepSeek API configuration
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL,
)

class PromptTemplate(BaseModel):
    id: str
    name: str
    template: str
    mode: str  # paper, code, marketing

# In-memory storage for templates and history
templates: List[PromptTemplate] = []
history: List[dict] = []

@app.get("/")
async def root():
    return FileResponse("../frontend/index.html")

@app.get("/templates")
async def get_templates():
    return templates

@app.post("/templates")
async def create_template(template: PromptTemplate):
    templates.append(template)
    return {"status": "ok", "template": template}

@app.websocket("/ws/write")
async def websocket_write(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            request = json.loads(data)
            mode = request.get("mode", "paper")
            user_input = request.get("input", "")
            template_id = request.get("template_id")
            
            # Find template
            template_text = ""
            if template_id:
                for t in templates:
                    if t.id == template_id:
                        template_text = t.template
                        break
            
            # Build prompt based on mode
            if mode == "paper":
                system_prompt = "你是一个学术论文写作助手。请帮助用户撰写学术论文的各个部分。"
            elif mode == "code":
                system_prompt = "你是一个编程助手。请帮助用户编写代码，解释代码，并提供最佳实践建议。"
            elif mode == "marketing":
                system_prompt = "你是一个营销文案专家。请帮助用户撰写吸引人的营销文案、广告语和宣传材料。"
            else:
                system_prompt = "你是一个写作助手。"
            
            if template_text:
                system_prompt += f"\n\n使用以下模板：\n{template_text}"
            
            # Stream response from DeepSeek
            try:
                stream = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_input}
                    ],
                    stream=True,
                )
                
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        await websocket.send_text(json.dumps({
                            "type": "chunk",
                            "content": chunk.choices[0].delta.content
                        }))
                
                # Send completion signal
                await websocket.send_text(json.dumps({
                    "type": "done",
                    "content": ""
                }))
                
                # Save to history
                history.append({
                    "mode": mode,
                    "input": user_input,
                    "template_id": template_id,
                })
                
            except Exception as e:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "content": str(e)
                }))
                
    except WebSocketDisconnect:
        pass

@app.get("/history")
async def get_history():
    return history

@app.get("/export/{index}")
async def export_content(index: int):
    if 0 <= index < len(history):
        item = history[index]
        # For simplicity, return the input and mode
        return {
            "mode": item["mode"],
            "input": item["input"],
            "template_id": item.get("template_id"),
        }
    return {"error": "Index out of range"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)