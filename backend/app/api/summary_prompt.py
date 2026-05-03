from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database.db import get_db
from app.models.summary_prompt import SummaryPromptTemplate, UserSummaryPromptConfig
from app.schemas.summary_prompt import (
    SummaryPromptTemplate as SummaryPromptTemplateSchema,
    UserSummaryPromptConfig as UserSummaryPromptConfigSchema,
    UserSummaryPromptConfigUpdateRequest

)
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/summary-prompts", tags=["summary-prompts"])


def get_or_create_user_configs(db: Session, user_id: int):
    """获取或初始化用户配置"""
    configs = db.query(UserSummaryPromptConfig).filter(
        UserSummaryPromptConfig.user_id == user_id
    ).order_by(UserSummaryPromptConfig.sort_order).all()
    
    if not configs:
        # 初始化用户配置，使用默认模板
        templates = db.query(SummaryPromptTemplate).filter(
            SummaryPromptTemplate.is_active == True
        ).order_by(SummaryPromptTemplate.sort_order).all()
        
        for idx, template in enumerate(templates):
            config = UserSummaryPromptConfig(
                user_id=user_id,
                template_id=template.id,
                sort_order=idx,
                is_enabled=True
            )
            db.add(config)
        db.commit()
        
        configs = db.query(UserSummaryPromptConfig).filter(
            UserSummaryPromptConfig.user_id == user_id
        ).order_by(UserSummaryPromptConfig.sort_order).all()
    
    return configs


@router.get("/templates", response_model=List[SummaryPromptTemplateSchema])
def get_templates(db: Session = Depends(get_db)):
    """获取所有可用的总结模板"""
    templates = db.query(SummaryPromptTemplate).filter(
        SummaryPromptTemplate.is_active == True
    ).order_by(SummaryPromptTemplate.sort_order).all()
    return templates


@router.get("/my-configs", response_model=List[UserSummaryPromptConfigSchema])
def get_my_configs(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取当前用户的配置"""
    user_id = int(current_user.get("sub"))
    configs = get_or_create_user_configs(db, user_id)
    return configs


@router.put("/my-configs", response_model=List[UserSummaryPromptConfigSchema])
def update_my_configs(
    request: UserSummaryPromptConfigUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新当前用户的配置"""
    user_id = int(current_user.get("sub"))
    
    # 删除旧配置
    db.query(UserSummaryPromptConfig).filter(
        UserSummaryPromptConfig.user_id == user_id
    ).delete()
    
    # 添加新配置
    new_configs = []
    for config_data in request.configs:
        config = UserSummaryPromptConfig(
            user_id=user_id,
            template_id=config_data.template_id,
            sort_order=config_data.sort_order,
            is_enabled=config_data.is_enabled
        )
        db.add(config)
        new_configs.append(config)
    
    db.commit()
    
    # 重新查询并返回
    configs = db.query(UserSummaryPromptConfig).filter(
        UserSummaryPromptConfig.user_id == user_id
    ).order_by(UserSummaryPromptConfig.sort_order).all()
    return configs
