# Img2Txt - 图片转文字应用

基于 B/S 架构的图片分析工具，使用通义千问视觉模型进行图片内容分析。

## 快速开始

### 1. 配置 API 密钥

```bash
cd backend
cp ../.env.example .env
# 编辑 .env，填入你的 DASHSCOPE_API_KEY
```

### 2. 安装依赖并启动后端

```bash
cd backend
pip install -r requirements.txt
python main.py
```

后端服务将在 http://localhost:8000 启动。

### 3. 打开前端

直接在浏览器中打开 `frontend/index.html` 文件，或使用任意 HTTP 服务器：

```bash
# Python
cd frontend
python -m http.server 3000

# Node.js (npx)
npx serve frontend
```

然后访问 http://localhost:3000

## 功能特性

- 拖拽或点击上传图片
- 支持 JPG、PNG、GIF、WebP 格式
- 最大 10MB 文件限制
- 通义千问视觉模型分析图片内容
- 流式输出识别结果
- Markdown 格式渲染
- 一键复制识别结果
- 响应式设计，支持移动端

## API 接口

### POST /api/analyze

分析图片内容

**请求体：**
```json
{
  "image": "base64_encoded_string",
  "mime_type": "image/png"
}
```

**响应：**
```json
{
  "success": true,
  "description": "图片描述内容..."
}
```

### GET /api/health

检查服务状态

### POST /api/analyze/stream

流式分析图片内容，响应为逐步输出的纯文本 Markdown。
