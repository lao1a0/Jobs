#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据模型定义
包含所有数据类
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime


@dataclass
class ContactInfo:
    """联系信息"""
    phone: Optional[str] = None
    email: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None


@dataclass
class Education:
    """教育背景"""
    degree: str = ""
    major: str = ""
    school: str = ""
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    gpa: Optional[float] = None


@dataclass
class Experience:
    """工作经验"""
    company: str = ""
    position: str = ""
    start_date: str = ""
    end_date: str = ""
    description: str = ""
    location: str = ""
    years: float = 0.0


@dataclass
class ResumeData:
    """简历数据"""
    raw_text: str = ""
    skills: List[str] = field(default_factory=list)
    education: List[str] = field(default_factory=list)
    experiences: List[Experience] = field(default_factory=list)
    languages: List[str] = field(default_factory=list)
    certifications: List[str] = field(default_factory=list)
    contact_info: ContactInfo = field(default_factory=ContactInfo)
    total_experience_years: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class JobData:
    """职位数据"""
    id: str = ""
    title: str = ""
    company: str = ""
    location: str = ""
    salary: str = ""
    description: str = ""
    required_skills: List[str] = field(default_factory=list)
    preferred_skills: List[str] = field(default_factory=list)
    required_experience_years: int = 0
    required_education: List[str] = field(default_factory=list)
    preferred_education: List[str] = field(default_factory=list)
    required_languages: List[str] = field(default_factory=list)
    preferred_certifications: List[str] = field(default_factory=list)
    benefits: List[str] = field(default_factory=list)
    publish_date: str = ""
    department: str = ""
    job_type: str = "全职"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MatchResult:
    """匹配结果"""
    job_id: str = ""
    job_title: str = ""
    company: str = ""
    match_score: float = 0.0
    match_reasons: List[str] = field(default_factory=list)
    skill_matches: List[str] = field(default_factory=list)
    experience_matches: List[str] = field(default_factory=list)
    education_matches: List[str] = field(default_factory=list)
    location: str = ""
    salary: str = ""
    confidence: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class MatchDetails:
    """详细匹配信息"""
    skill_score: float = 0.0
    experience_score: float = 0.0
    education_score: float = 0.0
    text_similarity: float = 0.0
    certification_score: float = 0.0
    language_score: float = 0.0
    missing_skills: List[str] = field(default_factory=list)
    matched_skills: List[str] = field(default_factory=list)
    experience_gap: float = 0.0
    education_gap: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class AnalysisResult:
    """分析结果"""
    resume_data: ResumeData
    job_data: JobData
    match_score: float
    match_details: MatchDetails
    match_result: MatchResult
