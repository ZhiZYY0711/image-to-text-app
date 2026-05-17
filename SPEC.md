# Image to Text Application - SPEC.md

## 1. Project Overview

- **Project Name**: Image to Text (Img2Txt)
- **Project Type**: Browser/Server Web Application
- **Core Functionality**: Upload an image and receive AI-powered description/OCR text via a Qwen vision model.
- **Target Users**: Anyone needing image content extraction or OCR

## 2. Technical Stack

- **Backend**: Python 3.11+ / FastAPI
- **Frontend**: Vanilla HTML/CSS/JS (no framework for simplicity)
- **LLM Integration**: Qwen vision model through DashScope OpenAI-compatible API
- **Image Processing**: Base64 encoding for transport

## 3. Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Browser   │────▶│   FastAPI   │────▶│  LLM API    │
│  (Frontend) │◀────│   Backend   │◀────│   Qwen VL   │
└─────────────┘     └─────────────┘     └─────────────┘
```

## 4. UI/UX Specification

### Layout Structure
- **Container**: Centered card layout, max-width 800px
- **Header**: App title and brief description
- **Main Area**:
  - Image upload zone (drag & drop + click to upload)
  - Image preview area
  - Result text area (read-only)
- **Footer**: Attribution and API status

### Visual Design

**Color Palette**
- Background: `#0f0f0f` (deep black)
- Card Background: `#1a1a1a` (dark gray)
- Primary Accent: `#7c3aed` (vivid purple)
- Secondary Accent: `#a855f7` (light purple)
- Text Primary: `#f5f5f5` (off-white)
- Text Secondary: `#a1a1aa` (muted gray)
- Border: `#27272a` (subtle border)
- Success: `#22c55e` (green)
- Error: `#ef4444` (red)

**Typography**
- Font Family: `"IBM Plex Sans", sans-serif` (Google Fonts)
- Heading (H1): 28px, weight 700
- Body: 15px, weight 400
- Monospace (result): `"IBM Plex Mono", monospace`, 14px

**Spacing**
- Card padding: 32px
- Section gaps: 24px
- Element gaps: 16px

**Visual Effects**
- Card: `box-shadow: 0 4px 24px rgba(0,0,0,0.4)`
- Upload zone: Dashed border, transitions on hover
- Buttons: Gradient background, scale on hover
- Upload zone glow on drag-over: `0 0 20px rgba(124,58,237,0.3)`

### Components

**Upload Zone**
- Default: Dashed border `#27272a`, rounded corners 12px
- Hover: Border color `#7c3aed`, background `rgba(124,58,237,0.05)`
- Drag-over: Border solid `#7c3aed`, glow effect
- Has file: Show thumbnail preview with remove button

**Submit Button**
- Default: Gradient `linear-gradient(135deg, #7c3aed, #a855f7)`
- Hover: Scale 1.02, brightness 1.1
- Disabled: Opacity 0.5, cursor not-allowed
- Loading: Show spinner, text "Processing..."

**Result Area**
- Background: `#0f0f0f`
- Border: 1px solid `#27272a`
- Border-radius: 8px
- Padding: 16px
- Max-height: 300px with scroll
- Copy button in top-right corner

## 5. Functionality Specification

### Core Features

1. **Image Upload**
   - Drag and drop support
   - Click to open file picker
   - Accept: `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`
   - Max file size: 10MB
   - Preview uploaded image

2. **Image to Text Conversion**
   - Send image to backend as base64
   - Backend wraps it as an OpenAI-compatible `image_url` data URI
   - Backend calls DashScope `/chat/completions` with `qwen3-vl-plus`
   - Stream returned Chinese Markdown text into the result area
   - Render Markdown in the browser
   - Support both description and OCR use cases

3. **Error Handling**
   - Invalid file type: Show error message
   - File too large: Show error message
   - API error: Display error with retry option
   - Network error: Graceful degradation message

4. **Copy Result**
   - One-click copy to clipboard
   - Visual feedback on copy success

### User Flow
1. User lands on page → sees upload zone
2. User uploads/drops image → preview shown
3. User clicks "Analyze Image" → button shows loading
4. Response received → result displayed
5. User copies result → success toast

### API Endpoints

**POST /api/analyze**
- Request: `{ "image": "base64_encoded_string", "mime_type": "image/png" }`
- Response: `{ "success": true, "description": "..." }` or `{ "success": false, "error": "..." }`

**GET /api/health**
- Response: `{ "status": "ok" }`

**POST /api/analyze/stream**
- Request: `{ "image": "base64_encoded_string", "mime_type": "image/png" }`
- Response: streamed UTF-8 Markdown text

## 6. Backend Specification

### Dependencies
- fastapi
- uvicorn
- httpx
- python-dotenv
- base64 (stdlib)

### Environment Variables
- `DASHSCOPE_API_KEY` - DashScope API key (required)
- `QWEN_BASE_URL` - DashScope OpenAI-compatible base URL, default "https://dashscope.aliyuncs.com/compatible-mode/v1"
- `QWEN_MODEL` - Qwen vision model to use, default "qwen3-vl-plus"
- `MAX_FILE_SIZE` - Max upload size in bytes, default 10485760 (10MB)

### LLM Prompt
```
You are an expert at analyzing images and providing detailed descriptions.
Analyze the provided image and give a comprehensive description of its contents.
If there's text in the image, extract it exactly as shown.
If it's a chart, diagram, or data visualization, describe the data shown.
Be specific and detailed in your analysis.
```

## 7. Acceptance Criteria

- [ ] Page loads without errors
- [ ] Upload zone accepts drag & drop
- [ ] Upload zone accepts click to upload
- [ ] Image preview displays after upload
- [ ] Invalid files show error message
- [ ] API call succeeds with valid image
- [ ] Result displays in text area
- [ ] Copy button copies text to clipboard
- [ ] Loading state shows during API call
- [ ] Error state displays on API failure
- [ ] Responsive on mobile viewport
