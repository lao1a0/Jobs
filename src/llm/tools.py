#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LangChain tool wrappers for resume matching.
"""

from typing import List, Dict, Any

from langchain_core.tools import tool

from ..core.pdf_processor import pdf_processor
from ..core.job_database import job_database


def _job_to_dict(job) -> Dict[str, Any]:
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "salary": job.salary,
        "description": job.description,
        "required_skills": job.required_skills,
        "preferred_skills": job.preferred_skills,
        "required_experience_years": job.required_experience_years,
        "required_education": job.required_education,
        "required_languages": job.required_languages,
        "preferred_certifications": job.preferred_certifications,
        "metadata": job.metadata,
    }


@tool
def extract_resume_text(resume_path: str) -> str:
    """Extract raw text from a resume PDF file path."""
    return pdf_processor.extract_text(resume_path)


@tool
def get_jobs_by_category(category: str) -> List[Dict[str, Any]]:
    """Return a list of jobs in a given category."""
    jobs = job_database.get_jobs_by_category(category)
    return [_job_to_dict(job) for job in jobs]
