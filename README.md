# AI Writing Assistant

基于 DeepSeek API 的智能写作助手，支持多种写作模式、自定义Prompt模板、流式输出、历史记录保存与一键导出。

## 功能特点

- **多种写作模式**：论文写作、代码编写、营销文案，一键切换
- **自定义Prompt模板**：创建和管理专属Prompt模板，提升写作效率
- **流式输出**：基于WebSocket实时流式输出，打字机效果
- **历史记录**：自动保存写作历史，随时查看和复用
- **一键导出**：将生成内容导出为TXT文件

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + WebSocket |
| AI接口 | DeepSeek API（兼容OpenAI SDK） |
| 前端 | HTML + CSS + JavaScript |
| 通信 | WebSocket流式传输 |

## 项目结构

```
ai-writing-assistant/
├── backend/
│   ├── main.py              # FastAPI主程序
│   └── requirements.txt     # Python依赖
├── frontend/
│   └── index.html           # 前端页面
├── .gitignore
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### 3. 访问应用

浏览器打开 http://localhost:8000

## 使用说明

1. **选择模式**：从下拉菜单选择写作模式（论文/代码/营销文案）
2. **输入内容**：在文本框中输入你的写作需求
3. **选择模板**：可选预设的Prompt模板（可自行扩展）
4. **开始写作**：点击按钮，实时查看AI生成内容
5. **导出结果**：点击导出按钮，下载TXT文件

## API接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 前端页面 |
| `/templates` | GET | 获取模板列表 |
| `/templates` | POST | 创建新模板 |
| `/ws/write` | WebSocket | 流式写作接口 |
| `/history` | GET | 获取历史记录 |
| `/export/{index}` | GET | 导出指定记录 |

## 环境变量

如需自定义API配置，可修改 `backend/main.py` 中的：

```python
DEEPSEEK_API_KEY = "your-api-key"
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
```

## License

MIT
