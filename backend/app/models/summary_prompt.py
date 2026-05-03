from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.db import Base


class SummaryPromptTemplate(Base):
    """总结提示词模板表"""
    __tablename__ = "t_summary_prompt_template"
    __table_args__ = {"comment": "总结提示词模板表"}

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    name = Column(String(200), nullable=False, comment="模板名称")
    section_title = Column(String(200), nullable=False, comment="章节标题")
    prompt_content = Column(Text, nullable=False, comment="提示词内容")
    is_active = Column(Boolean, default=True, comment="是否启用")
    sort_order = Column(Integer, default=0, comment="默认排序")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")


class UserSummaryPromptConfig(Base):
    """用户总结提示词配置表"""
    __tablename__ = "t_user_summary_prompt_config"
    __table_args__ = {"comment": "用户总结提示词配置表"}

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    template_id = Column(Integer, ForeignKey("t_summary_prompt_template.id"), nullable=False, comment="模板ID")
    sort_order = Column(Integer, default=0, comment="排序")
    is_enabled = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")

    # 关联
    template = relationship("SummaryPromptTemplate")
