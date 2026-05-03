from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class SummaryPromptTemplateBase(BaseModel):
    name: str
    section_title: str
    prompt_content: str
    is_active: bool = True
    sort_order: int = 0


class SummaryPromptTemplateCreate(SummaryPromptTemplateBase):
    pass


class SummaryPromptTemplateUpdate(SummaryPromptTemplateBase):
    pass


class SummaryPromptTemplate(SummaryPromptTemplateBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserSummaryPromptConfigBase(BaseModel):
    user_id: int
    template_id: int
    sort_order: int = 0
    is_enabled: bool = True


class UserSummaryPromptConfigCreate(BaseModel):
    template_id: int
    sort_order: int = 0
    is_enabled: bool = True


class UserSummaryPromptConfigUpdate(BaseModel):
    template_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_enabled: Optional[bool] = None


class UserSummaryPromptConfig(UserSummaryPromptConfigBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    template: Optional[SummaryPromptTemplate] = None

    class Config:
        from_attributes = True


class UserSummaryPromptConfigUpdateRequest(BaseModel):
    configs: List[UserSummaryPromptConfigCreate]
