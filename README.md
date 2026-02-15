# LLM Resume Matcher

LLM-based resume matching system using LangChain multi-agent workflow.

## Features
- PDF resume parsing
- Multi-agent LLM matching (resume analysis, job matching, explanation)
- Web UI for resume upload and ranked job results
- CLI for batch usage

## Quick Start

Install dependencies:
```bash
pip install -r requirements.txt
```

Set API key:
```bash
set OPENAI_API_KEY=your_key
```

Run web app:
```bash
uvicorn src.web.app:app --reload
```

Open `http://127.0.0.1:8000`.

## CLI Usage
```bash
python main.py --resume path/to/resume.pdf --category tech --top-k 5
```

Save results:
```bash
python main.py --resume path/to/resume.pdf --output results.json
```


