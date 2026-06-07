from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    cefr_level: str = raw_data.cefr_level
    target_accent: str = raw_data.target_accent
    streak_count: Union[int, float] = raw_data.streak_count
    total_sessions: Union[int, float] = raw_data.total_sessions
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "cefr_level": cefr_level,
        "streak_count": streak_count,
        "created_at_dt": created_at_dt,
        "target_accent": target_accent,
        "updated_at_dt": updated_at_dt,
        "total_sessions": total_sessions,
        "onboarding_completed": onboarding_completed,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    cefr_level: str = raw_data.cefr_level
    target_accent: str = raw_data.target_accent
    streak_count: Union[int, float] = raw_data.streak_count
    total_sessions: Union[int, float] = raw_data.total_sessions
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "cefr_level": cefr_level,
            "streak_count": streak_count,
            "created_at_dt": created_at_dt,
            "target_accent": target_accent,
            "updated_at_dt": updated_at_dt,
            "total_sessions": total_sessions,
            "onboarding_completed": onboarding_completed,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_scenarios(
    request: Request,
    db: Session,
):

    query = db.query(models.Scenarios)

    scenarios_all = query.all()
    scenarios_all = (
        [new_data.to_dict() for new_data in scenarios_all]
        if scenarios_all
        else scenarios_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenarios_all": scenarios_all},
    }
    return res


async def get_scenarios_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Scenarios)
    query = query.filter(and_(models.Scenarios.id == id))

    scenarios_one = query.first()

    scenarios_one = (
        (
            scenarios_one.to_dict()
            if hasattr(scenarios_one, "to_dict")
            else vars(scenarios_one)
        )
        if scenarios_one
        else scenarios_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenarios_one": scenarios_one},
    }
    return res


async def post_scenarios(
    request: Request,
    db: Session,
    raw_data: schemas.PostScenarios,
):
    title: str = raw_data.title
    description: str = raw_data.description
    category: str = raw_data.category
    cefr_level_min: str = raw_data.cefr_level_min
    cefr_level_max: str = raw_data.cefr_level_max
    estimated_duration_minutes: Union[int, float] = raw_data.estimated_duration_minutes
    tutor_persona: str = raw_data.tutor_persona
    system_prompt: str = raw_data.system_prompt
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "category": category,
        "is_active": is_active,
        "description": description,
        "created_at_dt": created_at_dt,
        "system_prompt": system_prompt,
        "tutor_persona": tutor_persona,
        "updated_at_dt": updated_at_dt,
        "cefr_level_max": cefr_level_max,
        "cefr_level_min": cefr_level_min,
        "estimated_duration_minutes": estimated_duration_minutes,
    }
    new_scenarios = models.Scenarios(**record_to_be_added)
    db.add(new_scenarios)
    db.commit()
    db.refresh(new_scenarios)
    scenarios_inserted_record = new_scenarios.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenarios_inserted_record": scenarios_inserted_record},
    }
    return res


async def put_scenarios_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScenariosId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    category: str = raw_data.category
    cefr_level_min: str = raw_data.cefr_level_min
    cefr_level_max: str = raw_data.cefr_level_max
    estimated_duration_minutes: Union[int, float] = raw_data.estimated_duration_minutes
    tutor_persona: str = raw_data.tutor_persona
    system_prompt: str = raw_data.system_prompt
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Scenarios)
    query = query.filter(and_(models.Scenarios.id == id))
    scenarios_edited_record = query.first()

    if scenarios_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "category": category,
            "is_active": is_active,
            "description": description,
            "created_at_dt": created_at_dt,
            "system_prompt": system_prompt,
            "tutor_persona": tutor_persona,
            "updated_at_dt": updated_at_dt,
            "cefr_level_max": cefr_level_max,
            "cefr_level_min": cefr_level_min,
            "estimated_duration_minutes": estimated_duration_minutes,
        }.items():
            setattr(scenarios_edited_record, key, value)

        db.commit()

        db.refresh(scenarios_edited_record)

        scenarios_edited_record = (
            scenarios_edited_record.to_dict()
            if hasattr(scenarios_edited_record, "to_dict")
            else vars(scenarios_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenarios_edited_record": scenarios_edited_record},
    }
    return res


async def delete_scenarios_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Scenarios)
    query = query.filter(and_(models.Scenarios.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scenarios_deleted = record_to_delete.to_dict()
    else:
        scenarios_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenarios_deleted": scenarios_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_scenario_recommendations(
    request: Request,
    db: Session,
):

    query = db.query(models.ScenarioRecommendations)

    scenario_recommendations_all = query.all()
    scenario_recommendations_all = (
        [new_data.to_dict() for new_data in scenario_recommendations_all]
        if scenario_recommendations_all
        else scenario_recommendations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenario_recommendations_all": scenario_recommendations_all},
    }
    return res


async def get_scenario_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScenarioRecommendations)
    query = query.filter(and_(models.ScenarioRecommendations.id == id))

    scenario_recommendations_one = query.first()

    scenario_recommendations_one = (
        (
            scenario_recommendations_one.to_dict()
            if hasattr(scenario_recommendations_one, "to_dict")
            else vars(scenario_recommendations_one)
        )
        if scenario_recommendations_one
        else scenario_recommendations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenario_recommendations_one": scenario_recommendations_one},
    }
    return res


async def post_scenario_recommendations(
    request: Request,
    db: Session,
    raw_data: schemas.PostScenarioRecommendations,
):
    profile_id: Union[int, float] = raw_data.profile_id
    scenario_id: Union[int, float] = raw_data.scenario_id
    recommendation_reason: str = raw_data.recommendation_reason
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "profile_id": profile_id,
        "scenario_id": scenario_id,
        "is_dismissed": is_dismissed,
        "created_at_dt": created_at_dt,
        "recommendation_reason": recommendation_reason,
    }
    new_scenario_recommendations = models.ScenarioRecommendations(**record_to_be_added)
    db.add(new_scenario_recommendations)
    db.commit()
    db.refresh(new_scenario_recommendations)
    scenario_recommendations_inserted_record = new_scenario_recommendations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "scenario_recommendations_inserted_record": scenario_recommendations_inserted_record
        },
    }
    return res


async def put_scenario_recommendations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScenarioRecommendationsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    scenario_id: Union[int, float] = raw_data.scenario_id
    recommendation_reason: str = raw_data.recommendation_reason
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ScenarioRecommendations)
    query = query.filter(and_(models.ScenarioRecommendations.id == id))
    scenario_recommendations_edited_record = query.first()

    if scenario_recommendations_edited_record:
        for key, value in {
            "id": id,
            "profile_id": profile_id,
            "scenario_id": scenario_id,
            "is_dismissed": is_dismissed,
            "created_at_dt": created_at_dt,
            "recommendation_reason": recommendation_reason,
        }.items():
            setattr(scenario_recommendations_edited_record, key, value)

        db.commit()

        db.refresh(scenario_recommendations_edited_record)

        scenario_recommendations_edited_record = (
            scenario_recommendations_edited_record.to_dict()
            if hasattr(scenario_recommendations_edited_record, "to_dict")
            else vars(scenario_recommendations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "scenario_recommendations_edited_record": scenario_recommendations_edited_record
        },
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    profile_id: Union[int, float] = raw_data.profile_id
    scenario_id: Union[int, float] = raw_data.scenario_id
    cefr_level: str = raw_data.cefr_level
    score_grammar: Union[int, float] = raw_data.score_grammar
    score_vocabulary: Union[int, float] = raw_data.score_vocabulary
    score_fluency: Union[int, float] = raw_data.score_fluency
    score_pronunciation: Union[int, float] = raw_data.score_pronunciation
    feedback_json: str = raw_data.feedback_json
    conversation_transcript: str = raw_data.conversation_transcript
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "cefr_level": cefr_level,
        "profile_id": profile_id,
        "ended_at_dt": ended_at_dt,
        "scenario_id": scenario_id,
        "feedback_json": feedback_json,
        "score_fluency": score_fluency,
        "score_grammar": score_grammar,
        "started_at_dt": started_at_dt,
        "score_vocabulary": score_vocabulary,
        "score_pronunciation": score_pronunciation,
        "conversation_transcript": conversation_transcript,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    scenario_id: Union[int, float] = raw_data.scenario_id
    cefr_level: str = raw_data.cefr_level
    score_grammar: Union[int, float] = raw_data.score_grammar
    score_vocabulary: Union[int, float] = raw_data.score_vocabulary
    score_fluency: Union[int, float] = raw_data.score_fluency
    score_pronunciation: Union[int, float] = raw_data.score_pronunciation
    feedback_json: str = raw_data.feedback_json
    conversation_transcript: str = raw_data.conversation_transcript
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "cefr_level": cefr_level,
            "profile_id": profile_id,
            "ended_at_dt": ended_at_dt,
            "scenario_id": scenario_id,
            "feedback_json": feedback_json,
            "score_fluency": score_fluency,
            "score_grammar": score_grammar,
            "started_at_dt": started_at_dt,
            "score_vocabulary": score_vocabulary,
            "score_pronunciation": score_pronunciation,
            "conversation_transcript": conversation_transcript,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_scenario_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScenarioRecommendations)
    query = query.filter(and_(models.ScenarioRecommendations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scenario_recommendations_deleted = record_to_delete.to_dict()
    else:
        scenario_recommendations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scenario_recommendations_deleted": scenario_recommendations_deleted},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def get_phrase_bank(
    request: Request,
    db: Session,
):

    query = db.query(models.PhraseBank)

    phrase_bank_all = query.all()
    phrase_bank_all = (
        [new_data.to_dict() for new_data in phrase_bank_all]
        if phrase_bank_all
        else phrase_bank_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"phrase_bank_all": phrase_bank_all},
    }
    return res


async def get_phrase_bank_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PhraseBank)
    query = query.filter(and_(models.PhraseBank.id == id))

    phrase_bank_one = query.first()

    phrase_bank_one = (
        (
            phrase_bank_one.to_dict()
            if hasattr(phrase_bank_one, "to_dict")
            else vars(phrase_bank_one)
        )
        if phrase_bank_one
        else phrase_bank_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"phrase_bank_one": phrase_bank_one},
    }
    return res


async def post_phrase_bank(
    request: Request,
    db: Session,
    raw_data: schemas.PostPhraseBank,
):
    profile_id: Union[int, float] = raw_data.profile_id
    session_id: Union[int, float] = raw_data.session_id
    user_said: str = raw_data.user_said
    correction: str = raw_data.correction
    natural_alternative: str = raw_data.natural_alternative
    explanation: str = raw_data.explanation
    topic_tag: str = raw_data.topic_tag
    is_learned: Union[int, float] = raw_data.is_learned
    review_interval_days: Union[int, float] = raw_data.review_interval_days
    next_review_at_dt: str = convert_to_datetime(raw_data.next_review_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "topic_tag": topic_tag,
        "user_said": user_said,
        "correction": correction,
        "is_learned": is_learned,
        "profile_id": profile_id,
        "session_id": session_id,
        "explanation": explanation,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "next_review_at_dt": next_review_at_dt,
        "natural_alternative": natural_alternative,
        "review_interval_days": review_interval_days,
    }
    new_phrase_bank = models.PhraseBank(**record_to_be_added)
    db.add(new_phrase_bank)
    db.commit()
    db.refresh(new_phrase_bank)
    phrase_bank_inserted_record = new_phrase_bank.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"phrase_bank_inserted_record": phrase_bank_inserted_record},
    }
    return res


async def put_phrase_bank_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPhraseBankId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    session_id: Union[int, float] = raw_data.session_id
    user_said: str = raw_data.user_said
    correction: str = raw_data.correction
    natural_alternative: str = raw_data.natural_alternative
    explanation: str = raw_data.explanation
    topic_tag: str = raw_data.topic_tag
    is_learned: Union[int, float] = raw_data.is_learned
    review_interval_days: Union[int, float] = raw_data.review_interval_days
    next_review_at_dt: str = convert_to_datetime(raw_data.next_review_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PhraseBank)
    query = query.filter(and_(models.PhraseBank.id == id))
    phrase_bank_edited_record = query.first()

    if phrase_bank_edited_record:
        for key, value in {
            "id": id,
            "topic_tag": topic_tag,
            "user_said": user_said,
            "correction": correction,
            "is_learned": is_learned,
            "profile_id": profile_id,
            "session_id": session_id,
            "explanation": explanation,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "next_review_at_dt": next_review_at_dt,
            "natural_alternative": natural_alternative,
            "review_interval_days": review_interval_days,
        }.items():
            setattr(phrase_bank_edited_record, key, value)

        db.commit()

        db.refresh(phrase_bank_edited_record)

        phrase_bank_edited_record = (
            phrase_bank_edited_record.to_dict()
            if hasattr(phrase_bank_edited_record, "to_dict")
            else vars(phrase_bank_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"phrase_bank_edited_record": phrase_bank_edited_record},
    }
    return res


async def delete_phrase_bank_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PhraseBank)
    query = query.filter(and_(models.PhraseBank.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        phrase_bank_deleted = record_to_delete.to_dict()
    else:
        phrase_bank_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"phrase_bank_deleted": phrase_bank_deleted},
    }
    return res


async def get_cefr_level_history(
    request: Request,
    db: Session,
):

    query = db.query(models.CefrLevelHistory)

    cefr_level_history_all = query.all()
    cefr_level_history_all = (
        [new_data.to_dict() for new_data in cefr_level_history_all]
        if cefr_level_history_all
        else cefr_level_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cefr_level_history_all": cefr_level_history_all},
    }
    return res


async def get_cefr_level_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CefrLevelHistory)
    query = query.filter(and_(models.CefrLevelHistory.id == id))

    cefr_level_history_one = query.first()

    cefr_level_history_one = (
        (
            cefr_level_history_one.to_dict()
            if hasattr(cefr_level_history_one, "to_dict")
            else vars(cefr_level_history_one)
        )
        if cefr_level_history_one
        else cefr_level_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cefr_level_history_one": cefr_level_history_one},
    }
    return res


async def post_cefr_level_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostCefrLevelHistory,
):
    profile_id: Union[int, float] = raw_data.profile_id
    session_id: Union[int, float] = raw_data.session_id
    cefr_level_before: str = raw_data.cefr_level_before
    cefr_level_after: str = raw_data.cefr_level_after
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "profile_id": profile_id,
        "session_id": session_id,
        "changed_at_dt": changed_at_dt,
        "cefr_level_after": cefr_level_after,
        "cefr_level_before": cefr_level_before,
    }
    new_cefr_level_history = models.CefrLevelHistory(**record_to_be_added)
    db.add(new_cefr_level_history)
    db.commit()
    db.refresh(new_cefr_level_history)
    cefr_level_history_inserted_record = new_cefr_level_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cefr_level_history_inserted_record": cefr_level_history_inserted_record
        },
    }
    return res


async def put_cefr_level_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCefrLevelHistoryId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    session_id: Union[int, float] = raw_data.session_id
    cefr_level_before: str = raw_data.cefr_level_before
    cefr_level_after: str = raw_data.cefr_level_after
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.CefrLevelHistory)
    query = query.filter(and_(models.CefrLevelHistory.id == id))
    cefr_level_history_edited_record = query.first()

    if cefr_level_history_edited_record:
        for key, value in {
            "id": id,
            "profile_id": profile_id,
            "session_id": session_id,
            "changed_at_dt": changed_at_dt,
            "cefr_level_after": cefr_level_after,
            "cefr_level_before": cefr_level_before,
        }.items():
            setattr(cefr_level_history_edited_record, key, value)

        db.commit()

        db.refresh(cefr_level_history_edited_record)

        cefr_level_history_edited_record = (
            cefr_level_history_edited_record.to_dict()
            if hasattr(cefr_level_history_edited_record, "to_dict")
            else vars(cefr_level_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cefr_level_history_edited_record": cefr_level_history_edited_record},
    }
    return res


async def delete_cefr_level_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CefrLevelHistory)
    query = query.filter(and_(models.CefrLevelHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cefr_level_history_deleted = record_to_delete.to_dict()
    else:
        cefr_level_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cefr_level_history_deleted": cefr_level_history_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJnYW1pbmdmcm9tcGVha3NAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiZTVkZjc2OTI1YWI2NDVlNWIzYjIzYjBkMjc3ZjdjZmEiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQW5vb3AiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE0NDEwMzUsICJleHBpcnlfdGltZSI6IDE3ODE0NDEwMzV9UJqqkyZXE7G4ypOQLH3k_ooUk13Yhpp3qDwMssBpinlLSskvssiakt87YkehIB-GQhO_ZcS56e6vrrzpIaXdDQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f5dad49616b54d1caa574435dff54676",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """sKBS1i5Jq79lUjuzDv46gBbpE3dFZBbEbVCC4GQQbu0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """sKBS1i5Jq79lUjuzDv46gBbpE3dFZBbEbVCC4GQQbu0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """sKBS1i5Jq79lUjuzDv46gBbpE3dFZBbEbVCC4GQQbu0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
