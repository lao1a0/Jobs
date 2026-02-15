#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
职位数据库模块
负责管理和存储职位信息
"""

import json
import logging
from typing import Dict, List, Optional
from pathlib import Path
from ..models.models import JobData
from ..utils.config_loader import config_loader

# 设置日志
logger = logging.getLogger(__name__)


class JobDatabase:
    """职位数据库类"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.jobs_dir = self.data_dir / "jobs"
        self.config_dir = self.data_dir / "config"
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
                jobs_data = config_loader.load_job_data(category)
                
                for job_dict in jobs_data:
                    job = self._dict_to_job_data(job_dict)
                    if not job.metadata.get('category'):
                        job.metadata['category'] = category
                    self.jobs.append(job)
                    total_jobs += 1
                
                logger.info(f"从 {job_file.name} 加载了 {len(jobs_data)} 个职位")
                
            except Exception as e:
                logger.error(f"加载职位文件失败 {job_file}: {str(e)}")
        
        logger.info(f"总共加载了 {total_jobs} 个职位")
    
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
        
        # 这里可以创建一些默认的职位数据
        # 为了简化，我们直接使用配置文件中的数据
        try:
            categories = config_loader.get_available_categories()
            if categories:
                self._load_all_jobs()
            else:
                logger.error("没有可用的职位类别")
                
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
    
    def add_job(self, job_data: Dict) -> bool:
        """添加新职位"""
        try:
            # 生成唯一ID
            job_id = f"job_{len(self.jobs) + 1:06d}"
            
            job = self._dict_to_job_data(job_data)
            job.id = job_id
            
            self.jobs.append(job)
            logger.info(f"成功添加职位: {job.title}")
            return True
            
        except Exception as e:
            logger.error(f"添加职位失败: {str(e)}")
            return False
    
    def update_job(self, job_id: str, job_data: Dict) -> bool:
        """更新职位信息"""
        try:
            for i, job in enumerate(self.jobs):
                if job.id == job_id:
                    updated_job = self._dict_to_job_data(job_data)
                    updated_job.id = job_id  # 保持ID不变
                    self.jobs[i] = updated_job
                    logger.info(f"成功更新职位: {job_id}")
                    return True
            return False
            
        except Exception as e:
            logger.error(f"更新职位失败: {str(e)}")
            return False
    
    def delete_job(self, job_id: str) -> bool:
        """删除职位"""
        try:
            original_count = len(self.jobs)
            self.jobs = [job for job in self.jobs if job.id != job_id]
            
            if len(self.jobs) < original_count:
                logger.info(f"成功删除职位: {job_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"删除职位失败: {str(e)}")
            return False
    
    def export_to_json(self, filename: str) -> bool:
        """导出职位数据到JSON"""
        try:
            jobs_data = []
            for job in self.jobs:
                job_dict = {
                    'id': job.id,
                    'title': job.title,
                    'company': job.company,
                    'location': job.location,
                    'salary': job.salary,
                    'description': job.description,
                    'required_skills': job.required_skills,
                    'preferred_skills': job.preferred_skills,
                    'required_experience_years': job.required_experience_years,
                    'required_education': job.required_education,
                    'preferred_education': job.preferred_education,
                    'required_languages': job.required_languages,
                    'preferred_certifications': job.preferred_certifications,
                    'benefits': job.benefits,
                    'publish_date': job.publish_date,
                    'department': job.department,
                    'job_type': job.job_type,
                    'metadata': job.metadata
                }
                jobs_data.append(job_dict)
            
            # 保存到文件
            output_path = self.jobs_dir / filename
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(jobs_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"职位数据已导出到: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"导出失败: {str(e)}")
            return False


# 全局职位数据库实例
job_database = JobDatabase()
