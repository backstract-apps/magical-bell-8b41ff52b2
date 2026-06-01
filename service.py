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


async def get_agents(
    request: Request,
    db: Session,
):

    query = db.query(models.Agents)

    agents_all = query.all()
    agents_all = (
        [new_data.to_dict() for new_data in agents_all] if agents_all else agents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_all": agents_all},
    }
    return res


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def get_sales(
    request: Request,
    db: Session,
):

    query = db.query(models.Sales)

    sales_all = query.all()
    sales_all = (
        [new_data.to_dict() for new_data in sales_all] if sales_all else sales_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_all": sales_all},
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


async def get_leads(
    request: Request,
    db: Session,
):

    query = db.query(models.Leads)

    leads_all = query.all()
    leads_all = (
        [new_data.to_dict() for new_data in leads_all] if leads_all else leads_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_all": leads_all},
    }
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

    secret_key = """FXXvcpAfrc2LXtm_sMHtb7loCElhS6whW4eCNLJVN20="""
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


async def get_agents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Agents)
    query = query.filter(and_(models.Agents.id == id))

    agents_one = query.first()

    agents_one = (
        (agents_one.to_dict() if hasattr(agents_one, "to_dict") else vars(agents_one))
        if agents_one
        else agents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_one": agents_one},
    }
    return res


async def post_agents(
    request: Request,
    db: Session,
    raw_data: schemas.PostAgents,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    zone: str = raw_data.zone
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "zone": zone,
        "phone": phone,
        "user_id": user_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
    }
    new_agents = models.Agents(**record_to_be_added)
    db.add(new_agents)
    db.commit()
    db.refresh(new_agents)
    agents_inserted_record = new_agents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_inserted_record": agents_inserted_record},
    }
    return res


async def put_agents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAgentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    zone: str = raw_data.zone
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Agents)
    query = query.filter(and_(models.Agents.id == id))
    agents_edited_record = query.first()

    if agents_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "zone": zone,
            "phone": phone,
            "user_id": user_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(agents_edited_record, key, value)

        db.commit()

        db.refresh(agents_edited_record)

        agents_edited_record = (
            agents_edited_record.to_dict()
            if hasattr(agents_edited_record, "to_dict")
            else vars(agents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_edited_record": agents_edited_record},
    }
    return res


async def delete_agents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Agents)
    query = query.filter(and_(models.Agents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        agents_deleted = record_to_delete.to_dict()
    else:
        agents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_deleted": agents_deleted},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    lead_id: Union[int, float] = raw_data.lead_id
    agent_id: Union[int, float] = raw_data.agent_id
    title: str = raw_data.title
    description: str = raw_data.description
    priority: str = raw_data.priority
    status: str = raw_data.status
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "lead_id": lead_id,
        "agent_id": agent_id,
        "priority": priority,
        "description": description,
        "due_date_dt": due_date_dt,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: str = raw_data.id
    lead_id: Union[int, float] = raw_data.lead_id
    agent_id: Union[int, float] = raw_data.agent_id
    title: str = raw_data.title
    description: str = raw_data.description
    priority: str = raw_data.priority
    status: str = raw_data.status
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "lead_id": lead_id,
            "agent_id": agent_id,
            "priority": priority,
            "description": description,
            "due_date_dt": due_date_dt,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJnb3VyYXYuc2FjaGRldmFAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiODA5YjgyMzNhYzkxNDhhNmI0OGE0MjI3NWRjMDk1MDUiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExMiIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiR291cmF2U2FjaGRldmEiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODA5MDQ5ODYsICJleHBpcnlfdGltZSI6IDE3ODA5MDQ5ODZ9Km7tPo2r5MlR2g06Zg4h80ci-Oyh3GMZcjBF86TdEFp8Wm93TQeP_VO1REMdR7_f-D1qIXsRlUobdx2kmf1UDw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_bee7da83c0334e49afec349ef560bd52",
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


async def get_sales_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sales)
    query = query.filter(and_(models.Sales.id == id))

    sales_one = query.first()

    sales_one = (
        (sales_one.to_dict() if hasattr(sales_one, "to_dict") else vars(sales_one))
        if sales_one
        else sales_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_one": sales_one},
    }
    return res


async def post_sales(
    request: Request,
    db: Session,
    raw_data: schemas.PostSales,
):
    lead_id: Union[int, float] = raw_data.lead_id
    agent_id: Union[int, float] = raw_data.agent_id
    plan_type_id: Union[int, float] = raw_data.plan_type_id
    customer_name: str = raw_data.customer_name
    phone: str = raw_data.phone
    address: str = raw_data.address
    pincode: str = raw_data.pincode
    plan_name: str = raw_data.plan_name
    plan_value: float = raw_data.plan_value
    subscription_status: str = raw_data.subscription_status
    installation_date: str = convert_to_datetime(raw_data.installation_date)
    activated_at_dt: str = convert_to_datetime(raw_data.activated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "phone": phone,
        "address": address,
        "lead_id": lead_id,
        "pincode": pincode,
        "agent_id": agent_id,
        "plan_name": plan_name,
        "plan_value": plan_value,
        "plan_type_id": plan_type_id,
        "created_at_dt": created_at_dt,
        "customer_name": customer_name,
        "updated_at_dt": updated_at_dt,
        "activated_at_dt": activated_at_dt,
        "installation_date": installation_date,
        "subscription_status": subscription_status,
    }
    new_sales = models.Sales(**record_to_be_added)
    db.add(new_sales)
    db.commit()
    db.refresh(new_sales)
    sales_inserted_record = new_sales.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_inserted_record": sales_inserted_record},
    }
    return res


async def put_sales_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSalesId,
):
    id: str = raw_data.id
    lead_id: Union[int, float] = raw_data.lead_id
    agent_id: Union[int, float] = raw_data.agent_id
    plan_type_id: Union[int, float] = raw_data.plan_type_id
    customer_name: str = raw_data.customer_name
    phone: str = raw_data.phone
    address: str = raw_data.address
    pincode: str = raw_data.pincode
    plan_name: str = raw_data.plan_name
    plan_value: float = raw_data.plan_value
    subscription_status: str = raw_data.subscription_status
    installation_date: str = convert_to_datetime(raw_data.installation_date)
    activated_at_dt: str = convert_to_datetime(raw_data.activated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Sales)
    query = query.filter(and_(models.Sales.id == id))
    sales_edited_record = query.first()

    if sales_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "address": address,
            "lead_id": lead_id,
            "pincode": pincode,
            "agent_id": agent_id,
            "plan_name": plan_name,
            "plan_value": plan_value,
            "plan_type_id": plan_type_id,
            "created_at_dt": created_at_dt,
            "customer_name": customer_name,
            "updated_at_dt": updated_at_dt,
            "activated_at_dt": activated_at_dt,
            "installation_date": installation_date,
            "subscription_status": subscription_status,
        }.items():
            setattr(sales_edited_record, key, value)

        db.commit()

        db.refresh(sales_edited_record)

        sales_edited_record = (
            sales_edited_record.to_dict()
            if hasattr(sales_edited_record, "to_dict")
            else vars(sales_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_edited_record": sales_edited_record},
    }
    return res


async def delete_sales_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sales)
    query = query.filter(and_(models.Sales.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sales_deleted = record_to_delete.to_dict()
    else:
        sales_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_deleted": sales_deleted},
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


async def get_lead_sources(
    request: Request,
    db: Session,
):

    query = db.query(models.LeadSources)

    lead_sources_all = query.all()
    lead_sources_all = (
        [new_data.to_dict() for new_data in lead_sources_all]
        if lead_sources_all
        else lead_sources_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_sources_all": lead_sources_all},
    }
    return res


async def get_lead_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeadSources)
    query = query.filter(and_(models.LeadSources.id == id))

    lead_sources_one = query.first()

    lead_sources_one = (
        (
            lead_sources_one.to_dict()
            if hasattr(lead_sources_one, "to_dict")
            else vars(lead_sources_one)
        )
        if lead_sources_one
        else lead_sources_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_sources_one": lead_sources_one},
    }
    return res


async def post_lead_sources(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeadSources,
):
    name: str = raw_data.name
    is_paid: Union[int, float] = raw_data.is_paid
    monthly_budget: float = raw_data.monthly_budget
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_paid": is_paid,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "monthly_budget": monthly_budget,
    }
    new_lead_sources = models.LeadSources(**record_to_be_added)
    db.add(new_lead_sources)
    db.commit()
    db.refresh(new_lead_sources)
    lead_sources_inserted_record = new_lead_sources.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_sources_inserted_record": lead_sources_inserted_record},
    }
    return res


async def put_lead_sources_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeadSourcesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    is_paid: Union[int, float] = raw_data.is_paid
    monthly_budget: float = raw_data.monthly_budget
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LeadSources)
    query = query.filter(and_(models.LeadSources.id == id))
    lead_sources_edited_record = query.first()

    if lead_sources_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_paid": is_paid,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "monthly_budget": monthly_budget,
        }.items():
            setattr(lead_sources_edited_record, key, value)

        db.commit()

        db.refresh(lead_sources_edited_record)

        lead_sources_edited_record = (
            lead_sources_edited_record.to_dict()
            if hasattr(lead_sources_edited_record, "to_dict")
            else vars(lead_sources_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_sources_edited_record": lead_sources_edited_record},
    }
    return res


async def delete_lead_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeadSources)
    query = query.filter(and_(models.LeadSources.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lead_sources_deleted = record_to_delete.to_dict()
    else:
        lead_sources_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_sources_deleted": lead_sources_deleted},
    }
    return res


async def get_source_spend_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.SourceSpendLogs)

    source_spend_logs_all = query.all()
    source_spend_logs_all = (
        [new_data.to_dict() for new_data in source_spend_logs_all]
        if source_spend_logs_all
        else source_spend_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"source_spend_logs_all": source_spend_logs_all},
    }
    return res


async def get_source_spend_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SourceSpendLogs)
    query = query.filter(and_(models.SourceSpendLogs.id == id))

    source_spend_logs_one = query.first()

    source_spend_logs_one = (
        (
            source_spend_logs_one.to_dict()
            if hasattr(source_spend_logs_one, "to_dict")
            else vars(source_spend_logs_one)
        )
        if source_spend_logs_one
        else source_spend_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"source_spend_logs_one": source_spend_logs_one},
    }
    return res


async def post_source_spend_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSourceSpendLogs,
):
    lead_source_id: Union[int, float] = raw_data.lead_source_id
    spend_month: str = raw_data.spend_month
    amount_spent: float = raw_data.amount_spent
    recorded_by_agent_id: Union[int, float] = raw_data.recorded_by_agent_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "spend_month": spend_month,
        "amount_spent": amount_spent,
        "created_at_dt": created_at_dt,
        "lead_source_id": lead_source_id,
        "recorded_by_agent_id": recorded_by_agent_id,
    }
    new_source_spend_logs = models.SourceSpendLogs(**record_to_be_added)
    db.add(new_source_spend_logs)
    db.commit()
    db.refresh(new_source_spend_logs)
    source_spend_logs_inserted_record = new_source_spend_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "source_spend_logs_inserted_record": source_spend_logs_inserted_record
        },
    }
    return res


async def put_source_spend_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSourceSpendLogsId,
):
    id: str = raw_data.id
    lead_source_id: Union[int, float] = raw_data.lead_source_id
    spend_month: str = raw_data.spend_month
    amount_spent: float = raw_data.amount_spent
    recorded_by_agent_id: Union[int, float] = raw_data.recorded_by_agent_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SourceSpendLogs)
    query = query.filter(and_(models.SourceSpendLogs.id == id))
    source_spend_logs_edited_record = query.first()

    if source_spend_logs_edited_record:
        for key, value in {
            "id": id,
            "spend_month": spend_month,
            "amount_spent": amount_spent,
            "created_at_dt": created_at_dt,
            "lead_source_id": lead_source_id,
            "recorded_by_agent_id": recorded_by_agent_id,
        }.items():
            setattr(source_spend_logs_edited_record, key, value)

        db.commit()

        db.refresh(source_spend_logs_edited_record)

        source_spend_logs_edited_record = (
            source_spend_logs_edited_record.to_dict()
            if hasattr(source_spend_logs_edited_record, "to_dict")
            else vars(source_spend_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"source_spend_logs_edited_record": source_spend_logs_edited_record},
    }
    return res


async def delete_source_spend_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SourceSpendLogs)
    query = query.filter(and_(models.SourceSpendLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        source_spend_logs_deleted = record_to_delete.to_dict()
    else:
        source_spend_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"source_spend_logs_deleted": source_spend_logs_deleted},
    }
    return res


async def get_leads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Leads)
    query = query.filter(and_(models.Leads.id == id))

    leads_one = query.first()

    leads_one = (
        (leads_one.to_dict() if hasattr(leads_one, "to_dict") else vars(leads_one))
        if leads_one
        else leads_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_one": leads_one},
    }
    return res


async def post_leads(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeads,
):
    agent_id: Union[int, float] = raw_data.agent_id
    lead_source_id: Union[int, float] = raw_data.lead_source_id
    plan_type_id: Union[int, float] = raw_data.plan_type_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    pincode: str = raw_data.pincode
    source: str = raw_data.source
    stage: str = raw_data.stage
    plan_interested: str = raw_data.plan_interested
    notes: str = raw_data.notes
    lost_reason: str = raw_data.lost_reason
    converted_at_dt: str = convert_to_datetime(raw_data.converted_at_dt)
    last_contacted_at_dt: str = convert_to_datetime(raw_data.last_contacted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "notes": notes,
        "phone": phone,
        "stage": stage,
        "source": source,
        "address": address,
        "pincode": pincode,
        "agent_id": agent_id,
        "lost_reason": lost_reason,
        "plan_type_id": plan_type_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "lead_source_id": lead_source_id,
        "converted_at_dt": converted_at_dt,
        "plan_interested": plan_interested,
        "last_contacted_at_dt": last_contacted_at_dt,
    }
    new_leads = models.Leads(**record_to_be_added)
    db.add(new_leads)
    db.commit()
    db.refresh(new_leads)
    leads_inserted_record = new_leads.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_inserted_record": leads_inserted_record},
    }
    return res


async def put_leads_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeadsId,
):
    id: str = raw_data.id
    agent_id: Union[int, float] = raw_data.agent_id
    lead_source_id: Union[int, float] = raw_data.lead_source_id
    plan_type_id: Union[int, float] = raw_data.plan_type_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    pincode: str = raw_data.pincode
    source: str = raw_data.source
    stage: str = raw_data.stage
    plan_interested: str = raw_data.plan_interested
    notes: str = raw_data.notes
    lost_reason: str = raw_data.lost_reason
    converted_at_dt: str = convert_to_datetime(raw_data.converted_at_dt)
    last_contacted_at_dt: str = convert_to_datetime(raw_data.last_contacted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Leads)
    query = query.filter(and_(models.Leads.id == id))
    leads_edited_record = query.first()

    if leads_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "notes": notes,
            "phone": phone,
            "stage": stage,
            "source": source,
            "address": address,
            "pincode": pincode,
            "agent_id": agent_id,
            "lost_reason": lost_reason,
            "plan_type_id": plan_type_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "lead_source_id": lead_source_id,
            "converted_at_dt": converted_at_dt,
            "plan_interested": plan_interested,
            "last_contacted_at_dt": last_contacted_at_dt,
        }.items():
            setattr(leads_edited_record, key, value)

        db.commit()

        db.refresh(leads_edited_record)

        leads_edited_record = (
            leads_edited_record.to_dict()
            if hasattr(leads_edited_record, "to_dict")
            else vars(leads_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_edited_record": leads_edited_record},
    }
    return res


async def delete_leads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Leads)
    query = query.filter(and_(models.Leads.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leads_deleted = record_to_delete.to_dict()
    else:
        leads_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_deleted": leads_deleted},
    }
    return res


async def get_lead_interactions(
    request: Request,
    db: Session,
):

    query = db.query(models.LeadInteractions)

    lead_interactions_all = query.all()
    lead_interactions_all = (
        [new_data.to_dict() for new_data in lead_interactions_all]
        if lead_interactions_all
        else lead_interactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_interactions_all": lead_interactions_all},
    }
    return res


async def get_lead_interactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeadInteractions)
    query = query.filter(and_(models.LeadInteractions.id == id))

    lead_interactions_one = query.first()

    lead_interactions_one = (
        (
            lead_interactions_one.to_dict()
            if hasattr(lead_interactions_one, "to_dict")
            else vars(lead_interactions_one)
        )
        if lead_interactions_one
        else lead_interactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_interactions_one": lead_interactions_one},
    }
    return res


async def post_lead_interactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeadInteractions,
):
    lead_id: Union[int, float] = raw_data.lead_id
    agent_id: Union[int, float] = raw_data.agent_id
    interaction_type: str = raw_data.interaction_type
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "lead_id": lead_id,
        "agent_id": agent_id,
        "created_at_dt": created_at_dt,
        "interaction_type": interaction_type,
    }
    new_lead_interactions = models.LeadInteractions(**record_to_be_added)
    db.add(new_lead_interactions)
    db.commit()
    db.refresh(new_lead_interactions)
    lead_interactions_inserted_record = new_lead_interactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "lead_interactions_inserted_record": lead_interactions_inserted_record
        },
    }
    return res


async def put_lead_interactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeadInteractionsId,
):
    id: str = raw_data.id
    lead_id: Union[int, float] = raw_data.lead_id
    agent_id: Union[int, float] = raw_data.agent_id
    interaction_type: str = raw_data.interaction_type
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LeadInteractions)
    query = query.filter(and_(models.LeadInteractions.id == id))
    lead_interactions_edited_record = query.first()

    if lead_interactions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "lead_id": lead_id,
            "agent_id": agent_id,
            "created_at_dt": created_at_dt,
            "interaction_type": interaction_type,
        }.items():
            setattr(lead_interactions_edited_record, key, value)

        db.commit()

        db.refresh(lead_interactions_edited_record)

        lead_interactions_edited_record = (
            lead_interactions_edited_record.to_dict()
            if hasattr(lead_interactions_edited_record, "to_dict")
            else vars(lead_interactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_interactions_edited_record": lead_interactions_edited_record},
    }
    return res


async def delete_lead_interactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeadInteractions)
    query = query.filter(and_(models.LeadInteractions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lead_interactions_deleted = record_to_delete.to_dict()
    else:
        lead_interactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_interactions_deleted": lead_interactions_deleted},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    agent_id: Union[int, float] = raw_data.agent_id
    lead_id: Union[int, float] = raw_data.lead_id
    task_id: Union[int, float] = raw_data.task_id
    type: str = raw_data.type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "is_read": is_read,
        "lead_id": lead_id,
        "message": message,
        "task_id": task_id,
        "agent_id": agent_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    agent_id: Union[int, float] = raw_data.agent_id
    lead_id: Union[int, float] = raw_data.lead_id
    task_id: Union[int, float] = raw_data.task_id
    type: str = raw_data.type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "is_read": is_read,
            "lead_id": lead_id,
            "message": message,
            "task_id": task_id,
            "agent_id": agent_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_plan_types(
    request: Request,
    db: Session,
):

    query = db.query(models.PlanTypes)

    plan_types_all = query.all()
    plan_types_all = (
        [new_data.to_dict() for new_data in plan_types_all]
        if plan_types_all
        else plan_types_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plan_types_all": plan_types_all},
    }
    return res


async def get_lead_stage_history(
    request: Request,
    db: Session,
):

    query = db.query(models.LeadStageHistory)

    lead_stage_history_all = query.all()
    lead_stage_history_all = (
        [new_data.to_dict() for new_data in lead_stage_history_all]
        if lead_stage_history_all
        else lead_stage_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_stage_history_all": lead_stage_history_all},
    }
    return res


async def get_plan_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlanTypes)
    query = query.filter(and_(models.PlanTypes.id == id))

    plan_types_one = query.first()

    plan_types_one = (
        (
            plan_types_one.to_dict()
            if hasattr(plan_types_one, "to_dict")
            else vars(plan_types_one)
        )
        if plan_types_one
        else plan_types_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plan_types_one": plan_types_one},
    }
    return res


async def get_lead_stage_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeadStageHistory)
    query = query.filter(and_(models.LeadStageHistory.id == id))

    lead_stage_history_one = query.first()

    lead_stage_history_one = (
        (
            lead_stage_history_one.to_dict()
            if hasattr(lead_stage_history_one, "to_dict")
            else vars(lead_stage_history_one)
        )
        if lead_stage_history_one
        else lead_stage_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_stage_history_one": lead_stage_history_one},
    }
    return res


async def post_plan_types(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlanTypes,
):
    name: str = raw_data.name
    speed_mbps: Union[int, float] = raw_data.speed_mbps
    monthly_price: float = raw_data.monthly_price
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "speed_mbps": speed_mbps,
        "created_at_dt": created_at_dt,
        "monthly_price": monthly_price,
    }
    new_plan_types = models.PlanTypes(**record_to_be_added)
    db.add(new_plan_types)
    db.commit()
    db.refresh(new_plan_types)
    plan_types_inserted_record = new_plan_types.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plan_types_inserted_record": plan_types_inserted_record},
    }
    return res


async def post_lead_stage_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeadStageHistory,
):
    lead_id: Union[int, float] = raw_data.lead_id
    changed_by_agent_id: Union[int, float] = raw_data.changed_by_agent_id
    from_stage: str = raw_data.from_stage
    to_stage: str = raw_data.to_stage
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "lead_id": lead_id,
        "to_stage": to_stage,
        "from_stage": from_stage,
        "changed_at_dt": changed_at_dt,
        "changed_by_agent_id": changed_by_agent_id,
    }
    new_lead_stage_history = models.LeadStageHistory(**record_to_be_added)
    db.add(new_lead_stage_history)
    db.commit()
    db.refresh(new_lead_stage_history)
    lead_stage_history_inserted_record = new_lead_stage_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "lead_stage_history_inserted_record": lead_stage_history_inserted_record
        },
    }
    return res


async def put_lead_stage_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeadStageHistoryId,
):
    id: str = raw_data.id
    lead_id: Union[int, float] = raw_data.lead_id
    changed_by_agent_id: Union[int, float] = raw_data.changed_by_agent_id
    from_stage: str = raw_data.from_stage
    to_stage: str = raw_data.to_stage
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.LeadStageHistory)
    query = query.filter(and_(models.LeadStageHistory.id == id))
    lead_stage_history_edited_record = query.first()

    if lead_stage_history_edited_record:
        for key, value in {
            "id": id,
            "lead_id": lead_id,
            "to_stage": to_stage,
            "from_stage": from_stage,
            "changed_at_dt": changed_at_dt,
            "changed_by_agent_id": changed_by_agent_id,
        }.items():
            setattr(lead_stage_history_edited_record, key, value)

        db.commit()

        db.refresh(lead_stage_history_edited_record)

        lead_stage_history_edited_record = (
            lead_stage_history_edited_record.to_dict()
            if hasattr(lead_stage_history_edited_record, "to_dict")
            else vars(lead_stage_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_stage_history_edited_record": lead_stage_history_edited_record},
    }
    return res


async def delete_lead_stage_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeadStageHistory)
    query = query.filter(and_(models.LeadStageHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lead_stage_history_deleted = record_to_delete.to_dict()
    else:
        lead_stage_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lead_stage_history_deleted": lead_stage_history_deleted},
    }
    return res


async def put_plan_types_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlanTypesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    speed_mbps: Union[int, float] = raw_data.speed_mbps
    monthly_price: float = raw_data.monthly_price
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PlanTypes)
    query = query.filter(and_(models.PlanTypes.id == id))
    plan_types_edited_record = query.first()

    if plan_types_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "speed_mbps": speed_mbps,
            "created_at_dt": created_at_dt,
            "monthly_price": monthly_price,
        }.items():
            setattr(plan_types_edited_record, key, value)

        db.commit()

        db.refresh(plan_types_edited_record)

        plan_types_edited_record = (
            plan_types_edited_record.to_dict()
            if hasattr(plan_types_edited_record, "to_dict")
            else vars(plan_types_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plan_types_edited_record": plan_types_edited_record},
    }
    return res


async def delete_plan_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlanTypes)
    query = query.filter(and_(models.PlanTypes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        plan_types_deleted = record_to_delete.to_dict()
    else:
        plan_types_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plan_types_deleted": plan_types_deleted},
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

    secret_key = """FXXvcpAfrc2LXtm_sMHtb7loCElhS6whW4eCNLJVN20="""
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
            """FXXvcpAfrc2LXtm_sMHtb7loCElhS6whW4eCNLJVN20=""",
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
