# AstraInk — AI Tattoo Consultant & Designer

AstraInk is a web application that helps users design custom tattoos through an AI-powered conversational interface. The AI acts as a tattoo consultant, asking guided questions to understand your vision, then generates a professional tattoo design using FLUX.1 image generation.

## Features

- 🤖 **AI Tattoo Consultant**: Chat interface with smart questions about your tattoo concept
- 🎨 **11 Tattoo Styles**: Minimal line-art, Geometric, Realistic, Traditional, Japanese, Fine-line, Dotwork, Abstract, Tribal, Script, Blackwork
- 🖼️ **Reference Images**: Upload reference images to influence the design
- ✨ **AI-Generated Designs**: Professional tattoo designs via FLUX.1
- 🔄 **Iterative Refinement**: Request modifications and regenerate
- 💾 **Download Designs**: Save your final design as an image

## Tech Stack

**Frontend:** React 18, TypeScript, Vite  
**Backend:** Python 3, Flask, OpenAI API, FLUX.1 (via Replicate)  
**Architecture:** Stateless (no database required)

## Prerequisites

- Python 3.9+
- Node.js 18+
- OpenAI API key ([Get here](https://platform.openai.com/api-keys))
- Replicate API token ([Get here](https://replicate.com/account/api-tokens))

## Installation

### 1. Backend Setup

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env

# Edit .env and add your API keys:
# OPENAI_API_KEY=sk-...
# FLUX_API_URL=https://api.replicate.com/v1/predictions
# FLUX_API_KEY=r8_...
```

### 2. Frontend Setup

```powershell
# Navigate to frontend
cd frontend

# Install dependencies
npm install
```

## Running the Application

### Start Backend
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python app.py
```
Backend runs on `http://localhost:8000`

### Start Frontend
```powershell
cd frontend
npm run dev
```
Frontend runs on `http://localhost:5173`

**Or use the convenience scripts:**
```powershell
# Terminal 1
.\start-backend.ps1

# Terminal 2
.\start-frontend.ps1
```

## Usage

1. Open `http://localhost:5173` in your browser
2. Describe your tattoo idea in the chat
3. Answer the AI's questions about style, size, placement, etc.
4. Optionally select a style and upload a reference image
5. Click "Generate Design" when ready
6. Request modifications if needed
7. Download your final design

## Project Structure

```
AstraInk/
├── backend/
│   ├── app.py                    # Flask application
│   ├── config.py                 # Configuration
│   ├── requirements.txt          # Python dependencies
│   ├── models/
│   │   └── tattoo_brief.py      # Data model
│   ├── services/
│   │   ├── llm_client.py        # OpenAI integration
│   │   ├── image_generator.py   # FLUX.1/Replicate integration
│   │   └── reference_storage.py # File uploads
│   └── uploads/                  # Reference images
└── frontend/
    ├── src/
    │   ├── components/           # React components
    │   ├── api.ts               # Backend API client
    │   └── types.ts             # TypeScript types
    ├── package.json
    └── vite.config.ts
```

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/chat` - Conversation with AI consultant
- `POST /api/generate-image` - Generate tattoo design
- `POST /api/upload-reference` - Upload reference image

## Configuration

The tattoo brief collects:
- Concept and meaning
- Style (from 11 supported styles)
- Size, orientation, placement
- Detail level (low/mid/high)
- Color preferences
- Text content and style
- Elements to include/avoid

## Development

**Build Frontend:**
```powershell
cd frontend
npm run build
```

**Lint & Format:**
Frontend uses TypeScript strict mode and Vite's default linting.

## Troubleshooting

**Backend won't start:**
- Verify `.env` file exists with valid API keys
- Check virtual environment is activated
- Run `pip install -r requirements.txt`

**Frontend won't start:**
- Verify Node.js 18+ is installed
- Run `npm install` in frontend directory
- Check console for errors

**Image generation fails:**
- Verify Replicate API key is correct
- Check backend console for error details
- Image generation takes ~10-15 seconds

## License

MIT License - See LICENSE file for details

## Contributing

This is a demonstration project. Feel free to fork and customize for your needs.
