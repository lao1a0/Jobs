#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM-based resume matcher using LangChain agents.
"""

from typing import List, Dict, Any, Optional

from ..models.models import MatchResult
from ..utils.logger import setup_logger
from .job_database import job_database
from ..llm.agents import ResumeAnalysisAgent, JobMatchingAgent, ExplanationAgent


class LLMResumeMatcher:
    def __init__(self, model_name: Optional[str] = None):
        self.logger = setup_logger("LLMResumeMatcher")
        self.resume_agent = ResumeAnalysisAgent(model_name=model_name)
        self.matching_agent = JobMatchingAgent(model_name=model_name)
        self.explanation_agent = ExplanationAgent(model_name=model_name)

    def match_resume(
        self,
        resume_path: str,
        category: str = "tech",
        top_k: int = 5,
    ) -> List[MatchResult]:
        self.logger.info("Starting LLM resume matching...")
        resume_summary = self.resume_agent.run(resume_path)
        self.logger.info("Resume summary generated.")

        matches = self.matching_agent.run(resume_summary, category, top_k)
        self.logger.info("Initial job matches generated.")

        jobs = job_database.get_jobs_by_category(category)
        job_dicts = [
            {
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "salary": job.salary,
                "description": job.description,
                "required_skills": job.required_skills,
                "required_experience_years": job.required_experience_years,
                "required_education": job.required_education,
                "required_languages": job.required_languages,
                "preferred_certifications": job.preferred_certifications,
            }
            for job in jobs
        ]
        refined = self.explanation_agent.run(resume_summary, job_dicts, matches)
        self.logger.info("Match reasons refined.")

        results: List[MatchResult] = []
        for match in refined.matches:
            if not match.match_reasons:
                continue
            job = job_database.get_job_by_id(match.job_id)
            if not job:
                continue
            results.append(
                MatchResult(
                    job_id=job.id,
                    job_title=job.title,
                    company=job.company,
                    match_score=float(match.match_score),
                    match_reasons=match.match_reasons,
                    skill_matches=match.skill_matches,
                    experience_matches=[],
                    education_matches=[],
                    location=job.location,
                    salary=job.salary,
                    confidence=min(float(match.match_score) / 100.0, 1.0),
                )
            )

        results.sort(key=lambda item: item.match_score, reverse=True)
        return results[:top_k]
