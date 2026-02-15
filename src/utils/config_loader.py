#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件加载器
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class ConfigLoader:
    """配置文件加载器"""
    
    def __init__(self, config_dir: str = "data/config"):
        self.config_dir = Path(config_dir)
        self._cache = {}
    
    def load_json_config(self, filename: str) -> Dict[str, Any]:
        """
        加载JSON配置文件
        
        Args:
            filename: 配置文件名
            
        Returns:
            配置数据
        """
        if filename in self._cache:
            return self._cache[filename]
        
        config_path = self.config_dir / filename
        
        if not config_path.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            self._cache[filename] = config
            return config
            
        except json.JSONDecodeError as e:
            raise ValueError(f"配置文件格式错误: {config_path} - {str(e)}")
        except Exception as e:
            raise RuntimeError(f"加载配置文件失败: {config_path} - {str(e)}")
    
    def load_skills_config(self) -> Dict[str, Any]:
        """加载技能配置"""
        return self.load_json_config("skills_config.json")
    
    def load_weights_config(self) -> Dict[str, Any]:
        """加载权重配置"""
        return self.load_json_config("weights_config.json")
    
    def load_job_data(self, category: str) -> list:
        """
        加载职位数据
        
        Args:
            category: 职位类别 (如: tech, design, management)
            
        Returns:
            职位数据列表
        """
        filename = f"{category}_jobs.json"
        config_path = self.config_dir.parent / "jobs" / filename
        
        if not config_path.exists():
            raise FileNotFoundError(f"职位数据文件不存在: {config_path}")
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
                
        except json.JSONDecodeError as e:
            raise ValueError(f"职位数据文件格式错误: {config_path} - {str(e)}")
        except Exception as e:
            raise RuntimeError(f"加载职位数据失败: {config_path} - {str(e)}")
    
    def get_available_categories(self) -> list:
        """获取可用的职位类别"""
        jobs_dir = self.config_dir.parent / "jobs"
        
        if not jobs_dir.exists():
            return []
        
        categories = []
        for file_path in jobs_dir.glob("*_jobs.json"):
            category = file_path.stem.replace("_jobs", "")
            categories.append(category)
        
        return categories
    
    def clear_cache(self):
        """清除配置缓存"""
        self._cache.clear()
    
    def reload_config(self, filename: str):
        """重新加载指定配置"""
        if filename in self._cache:
            del self._cache[filename]
        return self.load_json_config(filename)
    
    @staticmethod
    def save_config(data: Dict[str, Any], filepath: str):
        """
        保存配置到文件
        
        Args:
            data: 配置数据
            filepath: 文件路径
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            raise RuntimeError(f"保存配置文件失败: {filepath} - {str(e)}")


# 全局配置加载器实例
config_loader = ConfigLoader()
