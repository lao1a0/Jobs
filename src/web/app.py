#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastAPI frontend for resume matching.
"""

from pathlib import Path
import sys
from typing import List, Optional

from fastapi import FastAPI, File, Form, UploadFile, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from ..core.job_database import job_database

try:
    from ..core.llm_resume_matcher import LLMResumeMatcher
    from ..utils.config_loader import config_loader
except ImportError:
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root))
    from src.core.llm_resume_matcher import LLMResumeMatcher
    from src.utils.config_loader import config_loader


BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = Path("data") / "uploads"

app = FastAPI()
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/match")
async def match_resume(
    file: Optional[UploadFile] = File(None),
    uploaded_name: str = Form(""),
    category: str = Form("tech"),
    top_k: int = Form(5),
):
    if file and not file.filename.lower().endswith(".pdf"):
        return JSONResponse(
            status_code=400,
            content={"error": "Only PDF resumes are supported."},
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_path = None
    if file:
        file_path = UPLOAD_DIR / file.filename
        content = await file.read()
        file_path.write_bytes(content)
    elif uploaded_name:
        file_path = UPLOAD_DIR / uploaded_name
        if not file_path.exists():
            return JSONResponse(
                status_code=404,
                content={"error": "Uploaded resume not found."},
            )
    else:
        return JSONResponse(
            status_code=400,
            content={"error": "Please upload or select a resume file."},
        )

    matcher = LLMResumeMatcher(model_name=None)
    results = matcher.match_resume(str(file_path), category=category, top_k=top_k)

    response = []
    for result in results:
        job = job_database.get_job_by_id(result.job_id)
        if not job:
            normalized_id = "".join(ch for ch in result.job_id.lower() if ch.isalnum())
            for candidate in job_database.get_all_jobs():
                candidate_id = "".join(ch for ch in candidate.id.lower() if ch.isalnum())
                if candidate_id == normalized_id:
                    job = candidate
                    break
        response.append(
            {
                "job_id": result.job_id,
                "job_title": result.job_title,
                "company": result.company,
                "match_score": result.match_score,
                "match_reasons": result.match_reasons,
                "skill_matches": result.skill_matches,
                "location": result.location,
                "salary": result.salary,
                "confidence": result.confidence,
                "job_requirements": {
                    "required_skills": job.required_skills if job else [],
                    "required_experience_years": job.required_experience_years if job else 0,
                    "required_education": job.required_education if job else [],
                },
                "job_description": job.description if job else "",
            }
        )
    return JSONResponse(content={"results": response})


@app.post("/api/upload")
async def upload_resumes(files: List[UploadFile] = File(...)):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    saved = []
    for upload in files:
        if not upload.filename.lower().endswith(".pdf"):
            continue
        file_path = UPLOAD_DIR / upload.filename
        content = await upload.read()
        file_path.write_bytes(content)
        saved.append(upload.filename)
    return JSONResponse(content={"files": saved})


@app.get("/api/categories")
def list_categories():
    categories = config_loader.get_available_categories()
    labels = {
        "tech": "技术开发",
        "data": "数据分析",
        "ai": "人工智能",
        "ops": "系统运维",
        "design": "设计",
        "product": "产品",
        "marketing": "市场/运营",
        "sales": "销售",
        "finance": "财务",
        "hr": "人事",
    }
    return JSONResponse(
        content={
            "categories": categories,
            "category_labels": {key: labels.get(key, key) for key in categories},
        }
    )


@app.get("/api/uploads")
def list_uploads():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted([p.name for p in UPLOAD_DIR.glob("*.pdf")])
    return JSONResponse(content={"files": files})
