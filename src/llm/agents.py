#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LangChain-based multi-agent workflow for resume matching.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import AgentExecutor
from langchain.agents.openai_tools.base import create_openai_tools_agent

from .tools import extract_resume_text, get_jobs_by_category


class EducationDetail(BaseModel):
    degree: str = ""  # 博士、硕士、本科、专科
    school_name: str = ""
    school_ranking: str = ""  # 985、211、双一流、普通本科
    major: str = ""
    graduation_year: int = 0


class ExperienceDetail(BaseModel):
    company_name: str = ""
    company_ranking: str = ""  # 大厂、独角兽、外企、国企、创业公司
    position: str = ""
    start_date: str = ""
    end_date: str = ""
    duration_years: float = 0.0
    description: str = ""
    is_internship: bool = False


class ResumeSummary(BaseModel):
    skills: List[str] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)
    education_details: List[EducationDetail] = Field(default_factory=list)
    experience_details: List[ExperienceDetail] = Field(default_factory=list)
    total_experience_years: float = 0.0
    summary: str = ""
    # 新增维度
    highest_education_level: str = ""  # 最高学历等级
    top_school_ranking: str = ""  # 最高学校排名
    top_company_ranking: str = ""  # 最高公司排名
    big_tech_experience_years: float = 0.0  # 大厂经验年限
    unicorn_experience_years: float = 0.0  # 独角兽公司经验
    foreign_company_experience_years: float = 0.0  # 外企经验
    state_owned_experience_years: float = 0.0  # 国企经验
    startup_experience_years: float = 0.0  # 创业公司经验


class JobMatch(BaseModel):
    job_id: str
    match_score: float = 0.0
    match_reasons: List[str] = Field(default_factory=list)
    skill_matches: List[str] = Field(default_factory=list)


class JobMatchList(BaseModel):
    matches: List[JobMatch] = Field(default_factory=list)


def _build_llm(model_name: Optional[str] = None) -> ChatOpenAI:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(dotenv_path=env_path)
    base_url = os.getenv("OPENAI_API_BASE_URL")
    env_model = os.getenv("OPENAI_MODEL")
    return ChatOpenAI(
        model=model_name or env_model or "kimi-k2-turbo-preview",
        temperature=0.2,
        base_url=base_url,
    )


class ResumeAnalysisAgent:
    def __init__(self, model_name: Optional[str] = None):
        self.llm = _build_llm(model_name)
        self.parser = PydanticOutputParser(pydantic_object=ResumeSummary)
        self.tools = [extract_resume_text]
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "你是专业的简历分析助手。请详细分析简历内容，提取以下信息：\n"
                    "1. 技能列表：所有技术技能和软技能\n"
                    "2. 教育背景：详细的学历信息，包括学校名称、学历等级（博士/硕士/本科/专科）、"
                    "学校排名（985/211/双一流/普通本科）、专业、毕业年份\n"
                    "3. 工作经验：详细的工作经历，包括公司名称、公司类型（大厂/独角兽/外企/国企/创业公司）、"
                    "职位、工作时间、工作描述、实习经历\n"
                    "4. 计算各类经验年限：大厂经验、独角兽经验、外企经验、国企经验、创业公司经验\n"
                    "5. 确定最高学历等级和最高学校排名\n"
                    "6. 确定最高公司排名（按大厂>独角兽>外企>国企>创业公司排序）\n"
                    "请确保信息准确完整，使用工具提取简历文本后进行结构化分析。",
                ),
                (
                    "human",
                    "简历路径: {resume_path}\n{format_instructions}",
                ),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        agent = create_openai_tools_agent(self.llm, self.tools, self.prompt)
        self.executor = AgentExecutor(agent=agent, tools=self.tools, verbose=False)

    def run(self, resume_path: str) -> ResumeSummary:
        result = self.executor.invoke(
            {
                "resume_path": resume_path,
                "format_instructions": self.parser.get_format_instructions(),
            }
        )
        return self.parser.parse(result["output"])


class JobMatchingAgent:
    def __init__(self, model_name: Optional[str] = None):
        self.llm = _build_llm(model_name)
        self.parser = PydanticOutputParser(pydantic_object=JobMatchList)
        self.tools = [get_jobs_by_category]
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "你是专业的职位匹配助手。评分维度包括：\n"
                    "1. 技能匹配 (30%): 核心技术栈匹配度\n"
                    "2. 学历等级 (20%): 最高学历与职位要求的匹配（博士>硕士>本科>专科）\n"
                    "3. 学校排名 (15%): 学校层次匹配（985>211>双一流>普通本科）\n"
                    "4. 公司背景 (15%): 过往公司排名（大厂>独角兽>外企>国企>创业公司）\n"
                    "5. 工作年限 (10%): 相关经验年限匹配\n"
                    "6. 行业经验 (10%): 相关行业背景\n\n"
                    "评分标准：\n"
                    "- 90-100分: 完美匹配，学历/学校/公司背景都优秀\n"
                    "- 80-89分: 很好匹配，核心条件满足，有优势背景\n"
                    "- 70-79分: 良好匹配，基本满足要求\n"
                    "- 60-69分: 基本匹配，部分条件有差距\n"
                    "- <60分: 匹配度较低，需要提升\n\n"
                    "必须先用工具获取职位，再基于完整简历信息进行综合评分。"
                    "匹配分数请使用 0-100 的百分制数值，考虑所有维度权重。"
                    "返回前 K 个匹配结果，输出必须符合格式要求。",
                ),
                (
                    "human",
                    "职位类别: {category}\n返回前K个: {top_k}\n"
                    "简历摘要: {resume_summary}\n{format_instructions}",
                ),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        agent = create_openai_tools_agent(self.llm, self.tools, self.prompt)
        self.executor = AgentExecutor(agent=agent, tools=self.tools, verbose=False)

    def run(
        self,
        resume_summary: ResumeSummary,
        category: str,
        top_k: int,
    ) -> JobMatchList:
        result = self.executor.invoke(
            {
                "category": category,
                "top_k": top_k,
                "resume_summary": resume_summary.model_dump_json(),
                "format_instructions": self.parser.get_format_instructions(),
            }
        )
        return self.parser.parse(result["output"])


class ExplanationAgent:
    def __init__(self, model_name: Optional[str] = None):
        self.llm = _build_llm(model_name)
        self.parser = PydanticOutputParser(pydantic_object=JobMatchList)
        self.tools: List[Any] = []
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "你是专业的匹配解释助手。请基于以下维度生成详细的匹配解释：\n"
                    "1. 技能匹配：具体说明哪些技能匹配，哪些缺失\n"
                    "2. 学历背景：最高学历等级、学校排名分析\n"
                    "3. 公司背景：过往公司类型和经验年限\n"
                    "4. 综合评估：整体匹配度和改进建议\n\n"
                    "解释要求：\n"
                    "- 用中文，保持专业但易懂\n"
                    "- 具体指出优势和不足\n"
                    "- 提供可操作的改进建议\n"
                    "- 基于实际数据，不编造信息\n"
                    "输出必须符合格式要求。",
                ),
                (
                    "human",
                    "简历摘要: {resume_summary}\n职位数据: {job_data}\n"
                    "原始匹配结果: {matches}\n{format_instructions}",
                ),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        agent = create_openai_tools_agent(self.llm, self.tools, self.prompt)
        self.executor = AgentExecutor(agent=agent, tools=self.tools, verbose=False)

    def run(
        self,
        resume_summary: ResumeSummary,
        job_data: List[Dict[str, Any]],
        matches: JobMatchList,
    ) -> JobMatchList:
        result = self.executor.invoke(
            {
                "resume_summary": resume_summary.model_dump_json(),
                "job_data": job_data,
                "matches": matches.model_dump_json(),
                "format_instructions": self.parser.get_format_instructions(),
            }
        )
        return self.parser.parse(result["output"])
