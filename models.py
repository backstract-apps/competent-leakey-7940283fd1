from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CefrLevelHistory(Base):
    __tablename__ = "cefr_level_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    session_id = Column(Integer, nullable=True)
    cefr_level_before = Column(String)
    cefr_level_after = Column(String)
    changed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PhraseBank(Base):
    __tablename__ = "phrase_bank"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    session_id = Column(Integer)
    user_said = Column(String)
    correction = Column(String, nullable=True)
    natural_alternative = Column(String, nullable=True)
    explanation = Column(String, nullable=True)
    topic_tag = Column(String, nullable=True)
    is_learned = Column(Integer)
    review_interval_days = Column(Integer)
    next_review_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    cefr_level = Column(String)
    target_accent = Column(String)
    streak_count = Column(Integer)
    total_sessions = Column(Integer)
    onboarding_completed = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ScenarioRecommendations(Base):
    __tablename__ = "scenario_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    scenario_id = Column(Integer)
    recommendation_reason = Column(String, nullable=True)
    is_dismissed = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Scenarios(Base):
    __tablename__ = "scenarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    description = Column(String)
    category = Column(String)
    cefr_level_min = Column(String)
    cefr_level_max = Column(String)
    estimated_duration_minutes = Column(Integer)
    tutor_persona = Column(String, nullable=True)
    system_prompt = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sessions(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    scenario_id = Column(Integer)
    cefr_level = Column(String)
    score_grammar = Column(Integer)
    score_vocabulary = Column(Integer)
    score_fluency = Column(Integer)
    score_pronunciation = Column(Integer)
    feedback_json = Column(String, nullable=True)
    conversation_transcript = Column(String, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


