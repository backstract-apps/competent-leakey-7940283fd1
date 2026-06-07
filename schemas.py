from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CefrLevelHistory(BaseModel):
    profile_id: int
    session_id: Optional[Union[int, float]]=None
    cefr_level_before: str
    cefr_level_after: str
    changed_at_dt: Optional[Any]=None


class ReadCefrLevelHistory(BaseModel):
    profile_id: int
    session_id: Optional[Union[int, float]]=None
    cefr_level_before: str
    cefr_level_after: str
    changed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PhraseBank(BaseModel):
    profile_id: int
    session_id: int
    user_said: str
    correction: Optional[str]=None
    natural_alternative: Optional[str]=None
    explanation: Optional[str]=None
    topic_tag: Optional[str]=None
    is_learned: int
    review_interval_days: int
    next_review_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPhraseBank(BaseModel):
    profile_id: int
    session_id: int
    user_said: str
    correction: Optional[str]=None
    natural_alternative: Optional[str]=None
    explanation: Optional[str]=None
    topic_tag: Optional[str]=None
    is_learned: int
    review_interval_days: int
    next_review_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    cefr_level: str
    target_accent: str
    streak_count: int
    total_sessions: int
    onboarding_completed: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    cefr_level: str
    target_accent: str
    streak_count: int
    total_sessions: int
    onboarding_completed: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ScenarioRecommendations(BaseModel):
    profile_id: int
    scenario_id: int
    recommendation_reason: Optional[str]=None
    is_dismissed: int
    created_at_dt: Optional[Any]=None


class ReadScenarioRecommendations(BaseModel):
    profile_id: int
    scenario_id: int
    recommendation_reason: Optional[str]=None
    is_dismissed: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Scenarios(BaseModel):
    title: str
    description: str
    category: str
    cefr_level_min: str
    cefr_level_max: str
    estimated_duration_minutes: int
    tutor_persona: Optional[str]=None
    system_prompt: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadScenarios(BaseModel):
    title: str
    description: str
    category: str
    cefr_level_min: str
    cefr_level_max: str
    estimated_duration_minutes: int
    tutor_persona: Optional[str]=None
    system_prompt: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    profile_id: int
    scenario_id: int
    cefr_level: str
    score_grammar: int
    score_vocabulary: int
    score_fluency: int
    score_pronunciation: int
    feedback_json: Optional[str]=None
    conversation_transcript: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadSessions(BaseModel):
    profile_id: int
    scenario_id: int
    cefr_level: str
    score_grammar: int
    score_vocabulary: int
    score_fluency: int
    score_pronunciation: int
    feedback_json: Optional[str]=None
    conversation_transcript: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    cefr_level: str = Field(..., max_length=2)
    target_accent: str = Field(..., max_length=50)
    streak_count: Union[int, float] = Field(...)
    total_sessions: Union[int, float] = Field(...)
    onboarding_completed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    cefr_level: str = Field(..., max_length=2)
    target_accent: str = Field(..., max_length=50)
    streak_count: Union[int, float] = Field(...)
    total_sessions: Union[int, float] = Field(...)
    onboarding_completed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostScenarios(BaseModel):
    title: str = Field(..., max_length=150)
    description: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    cefr_level_min: str = Field(..., max_length=2)
    cefr_level_max: str = Field(..., max_length=2)
    estimated_duration_minutes: Union[int, float] = Field(...)
    tutor_persona: Optional[str]=None
    system_prompt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutScenariosId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=150)
    description: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    cefr_level_min: str = Field(..., max_length=2)
    cefr_level_max: str = Field(..., max_length=2)
    estimated_duration_minutes: Union[int, float] = Field(...)
    tutor_persona: Optional[str]=None
    system_prompt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostScenarioRecommendations(BaseModel):
    profile_id: Union[int, float] = Field(...)
    scenario_id: Union[int, float] = Field(...)
    recommendation_reason: Optional[str]=None
    is_dismissed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutScenarioRecommendationsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    scenario_id: Union[int, float] = Field(...)
    recommendation_reason: Optional[str]=None
    is_dismissed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    profile_id: Union[int, float] = Field(...)
    scenario_id: Union[int, float] = Field(...)
    cefr_level: str = Field(..., max_length=2)
    score_grammar: Union[int, float] = Field(...)
    score_vocabulary: Union[int, float] = Field(...)
    score_fluency: Union[int, float] = Field(...)
    score_pronunciation: Union[int, float] = Field(...)
    feedback_json: Optional[str]=None
    conversation_transcript: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    scenario_id: Union[int, float] = Field(...)
    cefr_level: str = Field(..., max_length=2)
    score_grammar: Union[int, float] = Field(...)
    score_vocabulary: Union[int, float] = Field(...)
    score_fluency: Union[int, float] = Field(...)
    score_pronunciation: Union[int, float] = Field(...)
    feedback_json: Optional[str]=None
    conversation_transcript: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPhraseBank(BaseModel):
    profile_id: Union[int, float] = Field(...)
    session_id: Union[int, float] = Field(...)
    user_said: str = Field(..., max_length=100)
    correction: Optional[str]=None
    natural_alternative: Optional[str]=None
    explanation: Optional[str]=None
    topic_tag: Optional[str]=None
    is_learned: Union[int, float] = Field(...)
    review_interval_days: Union[int, float] = Field(...)
    next_review_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPhraseBankId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    session_id: Union[int, float] = Field(...)
    user_said: str = Field(..., max_length=100)
    correction: Optional[str]=None
    natural_alternative: Optional[str]=None
    explanation: Optional[str]=None
    topic_tag: Optional[str]=None
    is_learned: Union[int, float] = Field(...)
    review_interval_days: Union[int, float] = Field(...)
    next_review_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCefrLevelHistory(BaseModel):
    profile_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    cefr_level_before: str = Field(..., max_length=2)
    cefr_level_after: str = Field(..., max_length=2)
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCefrLevelHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    cefr_level_before: str = Field(..., max_length=2)
    cefr_level_after: str = Field(..., max_length=2)
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScenariosIdQueryParams(BaseModel):
    """Query parameter validation for get_scenarios_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScenariosIdQueryParams(BaseModel):
    """Query parameter validation for delete_scenarios_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScenarioRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for get_scenario_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScenarioRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scenario_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPhraseBankIdQueryParams(BaseModel):
    """Query parameter validation for get_phrase_bank_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePhraseBankIdQueryParams(BaseModel):
    """Query parameter validation for delete_phrase_bank_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCefrLevelHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_cefr_level_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCefrLevelHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_cefr_level_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
