# 🎬 AI Video Assistant

An AI-powered video and meeting intelligence application that transforms YouTube videos and uploaded audio/video files into structured, searchable insights.

It uses speech recognition, Large Language Models (LLMs), and Retrieval-Augmented Generation (RAG) to help users understand video content, extract important information, and interact with transcripts through an AI-powered chat interface.

## ✨ Key Features

- **YouTube & File Input:** Process videos using YouTube URLs or uploaded audio/video files.
- **Speech-to-Text:** Generate transcripts using OpenAI Whisper.
- **Language Support:** Supports English and Hinglish processing modes.
- **AI Summarization:** Generate concise summaries of video content.
- **Automatic Title Generation:** Generate meaningful titles from transcripts.
- **Action Item Extraction:** Identify important tasks and action points.
- **Key Decision Extraction:** Extract important decisions from conversations.
- **Open Questions:** Identify unanswered questions from the discussion.
- **RAG-Based AI Chat:** Ask questions about video content and receive context-aware answers.
- **Transcript & Summary Export:** Download transcripts and summaries.
- **Live Pipeline Tracking:** Monitor each processing stage through the interface.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| Speech Recognition | OpenAI Whisper |
| LLM Providers | Groq, Mistral AI |
| AI Framework | LangChain |
| Vector Database | ChromaDB |
| Embeddings | HuggingFace Sentence Transformers |
| Audio Processing | Pydub |
| Video Extraction | yt-dlp |
| Environment Management | python-dotenv |

## ⚙️ How It Works

The application follows a six-stage processing pipeline:

1. **Audio Processing** – Extracts and prepares audio from the provided source.
2. **Transcription** – Converts audio into text using Whisper.
3. **Title Generation** – Generates a title based on the transcript.
4. **Summarization** – Creates an AI-generated summary.
5. **Information Extraction** – Extracts action items, key decisions, and open questions.
6. **RAG Engine** – Builds a retrieval-based question-answering system for interacting with the transcript.

## 📂 Project Structure

```text
AI-Video-Assistant/
│
├── app.py
├── main.py
├── config.toml
├── requirements.txt
├── .gitignore
│
├── core/
│   ├── extractor.py
│   ├── ragEngine.py
│   ├── summarizer.py
│   ├── transcriber.py
│   └── vector_store.py
│
└── utils/
    └── audio_processor.py
```

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/siddiquio786anas-crypto/AI-Video-Assistant.git
cd AI-Video-Assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows**
```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Install FFmpeg separately if it is not already available on your system. Whisper and audio processing may require it.

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
MISTRAL_API_KEY=your_mistral_api_key
```

Replace the placeholders with your own API keys.

**Important:** Never upload your `.env` file or expose API keys publicly.

### 5. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 💬 Using the Application

1. Enter a YouTube URL or upload an audio/video file.
2. Select the processing language.
3. Click **Analyse**.
4. Wait for the processing pipeline to complete.
5. Explore the generated summary, actions, decisions, questions, and transcript.
6. Open the Chat tab to ask questions about the video.

## 🔐 Environment Variables

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Access Groq-powered language model services |
| `MISTRAL_API_KEY` | Access Mistral AI services |

## 🔮 Future Improvements

- Support for more languages.
- Improved processing speed.
- Enhanced transcript search.
- Additional export formats.
- Deployment and cloud integration.

## 👨‍💻 Author

**Mohd Anas Parvez**

B.Tech Computer Science & Engineering Student

- GitHub: [@siddiquio786anas-crypto](https://github.com/siddiquio786anas-crypto)

---

⭐ If you find this project useful, consider giving it a star!
