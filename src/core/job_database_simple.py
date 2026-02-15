#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化职位数据库模块
不依赖复杂外部库
"""

import json
import logging
from typing import Dict, List, Optional
from pathlib import Path
from ..models.models import JobData

# 设置日志
logger = logging.getLogger(__name__)


class SimpleJobDatabase:
    """简化职位数据库类"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.jobs_dir = self.data_dir / "jobs"
        self.jobs: List[JobData] = []
        self._load_all_jobs()
    
    def _load_all_jobs(self) -> None:
        """加载所有职位数据"""
        logger.info("开始加载职位数据...")
        
        if not self.jobs_dir.exists():
            logger.warning(f"职位数据目录不存在: {self.jobs_dir}")
            self._create_sample_jobs()
            return
        
        # 获取所有职位文件
        job_files = list(self.jobs_dir.glob("*.json"))
        
        if not job_files:
            logger.warning("未找到职位数据文件")
            self._create_sample_jobs()
            return
        
        total_jobs = 0
        
        for job_file in job_files:
            try:
                category = job_file.stem.replace("_jobs", "")
                jobs_data = self._load_job_data_simple(category)
                
                for job_dict in jobs_data:
                    job = self._dict_to_job_data(job_dict)
                    self.jobs.append(job)
                    total_jobs += 1
                
                logger.info(f"从 {job_file.name} 加载了 {len(jobs_data)} 个职位")
                
            except Exception as e:
                logger.error(f"加载职位文件失败 {job_file}: {str(e)}")
        
        logger.info(f"总共加载了 {total_jobs} 个职位")
    
    def _load_job_data_simple(self, category: str) -> list:
        """简单加载职位数据"""
        filename = f"{category}_jobs.json"
        config_path = self.jobs_dir / filename
        
        if not config_path.exists():
            raise FileNotFoundError(f"职位数据文件不存在: {config_path}")
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
                
        except json.JSONDecodeError as e:
            raise ValueError(f"职位数据文件格式错误: {config_path} - {str(e)}")
        except Exception as e:
            raise RuntimeError(f"加载职位数据失败: {config_path} - {str(e)}")
    
    def _dict_to_job_data(self, job_dict: Dict) -> JobData:
        """将字典转换为JobData对象"""
        return JobData(
            id=job_dict.get('id', ''),
            title=job_dict.get('title', ''),
            company=job_dict.get('company', ''),
            location=job_dict.get('location', ''),
            salary=job_dict.get('salary', ''),
            description=job_dict.get('description', ''),
            required_skills=job_dict.get('required_skills', []),
            preferred_skills=job_dict.get('preferred_skills', []),
            required_experience_years=job_dict.get('required_experience_years', 0),
            required_education=job_dict.get('required_education', []),
            preferred_education=job_dict.get('preferred_education', []),
            required_languages=job_dict.get('required_languages', []),
            preferred_certifications=job_dict.get('preferred_certifications', []),
            benefits=job_dict.get('benefits', []),
            publish_date=job_dict.get('publish_date', ''),
            department=job_dict.get('department', ''),
            job_type=job_dict.get('job_type', '全职'),
            metadata=job_dict.get('metadata', {})
        )
    
    def _create_sample_jobs(self) -> None:
        """创建示例职位数据"""
        logger.info("创建示例职位数据...")
        
        # 直接加载现有的职位数据
        try:
            job_files = list(self.jobs_dir.glob("*.json"))
            if job_files:
                self._load_all_jobs()
            else:
                logger.error("没有可用的职位数据文件")
                
        except Exception as e:
            logger.error(f"创建示例职位数据失败: {str(e)}")
    
    def get_all_jobs(self) -> List[JobData]:
        """获取所有职位"""
        return self.jobs
    
    def get_job_by_id(self, job_id: str) -> Optional[JobData]:
        """根据ID获取职位"""
        for job in self.jobs:
            if job.id == job_id:
                return job
        return None
    
    def get_jobs_by_company(self, company: str) -> List[JobData]:
        """根据公司获取职位"""
        return [job for job in self.jobs if job.company == company]
    
    def get_jobs_by_location(self, location: str) -> List[JobData]:
        """根据地点获取职位"""
        return [job for job in self.jobs if job.location == location]
    
    def get_jobs_by_skills(self, skills: List[str]) -> List[JobData]:
        """根据技能获取职位"""
        matched_jobs = []
        
        for job in self.jobs:
            job_skills = job.required_skills + job.preferred_skills
            if any(skill.lower() in [js.lower() for js in job_skills] for skill in skills):
                matched_jobs.append(job)
        
        return matched_jobs
    
    def search_jobs(self, keyword: str) -> List[JobData]:
        """搜索职位"""
        keyword_lower = keyword.lower()
        matched_jobs = []
        
        for job in self.jobs:
            # 搜索标题、公司、描述、技能等字段
            searchable_fields = [
                job.title,
                job.company,
                job.description,
                ' '.join(job.required_skills),
                ' '.join(job.preferred_skills)
            ]
            
            if any(keyword_lower in field.lower() for field in searchable_fields):
                matched_jobs.append(job)
        
        return matched_jobs
    
    def get_jobs_by_category(self, category: str) -> List[JobData]:
        """根据类别获取职位"""
        return [job for job in self.jobs 
                if job.metadata.get('category', '').lower() == category.lower()]
    
    def get_job_statistics(self) -> Dict:
        """获取职位统计信息"""
        if not self.jobs:
            return {}
        
        companies = {}
        locations = {}
        skills = {}
        categories = {}
        
        for job in self.jobs:
            # 公司统计
            company = job.company or "Unknown"
            companies[company] = companies.get(company, 0) + 1
            
            # 地点统计
            location = job.location or "Unknown"
            locations[location] = locations.get(location, 0) + 1
            
            # 类别统计
            category = job.metadata.get('category', 'Unknown')
            categories[category] = categories.get(category, 0) + 1
            
            # 技能统计
            job_skills = job.required_skills + job.preferred_skills
            for skill in job_skills:
                skills[skill] = skills.get(skill, 0) + 1
        
        return {
            'total_jobs': len(self.jobs),
            'companies': companies,
            'locations': locations,
            'categories': categories,
            'top_skills': dict(sorted(skills.items(), key=lambda x: x[1], reverse=True)[:10])
        }
    
    def get_available_categories(self) -> list:
        """获取可用的职位类别"""
        if not self.jobs_dir.exists():
            return []
        
        categories = []
        for file_path in self.jobs_dir.glob("*_jobs.json"):
            category = file_path.stem.replace("_jobs", "")
            categories.append(category)
        
        return categories


# 全局简化职位数据库实例
simple_job_database = SimpleJobDatabase()
