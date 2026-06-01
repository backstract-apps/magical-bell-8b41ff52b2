from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Agents(BaseModel):
    user_id: int
    name: str
    phone: Optional[str]=None
    zone: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadAgents(BaseModel):
    user_id: int
    name: str
    phone: Optional[str]=None
    zone: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeadInteractions(BaseModel):
    lead_id: int
    agent_id: int
    interaction_type: str
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadLeadInteractions(BaseModel):
    lead_id: int
    agent_id: int
    interaction_type: str
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeadSources(BaseModel):
    name: str
    is_paid: int
    monthly_budget: Optional[float]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadLeadSources(BaseModel):
    name: str
    is_paid: int
    monthly_budget: Optional[float]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeadStageHistory(BaseModel):
    lead_id: int
    changed_by_agent_id: Optional[Union[int, float]]=None
    from_stage: Optional[str]=None
    to_stage: str
    changed_at_dt: Optional[Any]=None


class ReadLeadStageHistory(BaseModel):
    lead_id: int
    changed_by_agent_id: Optional[Union[int, float]]=None
    from_stage: Optional[str]=None
    to_stage: str
    changed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Leads(BaseModel):
    agent_id: Optional[Union[int, float]]=None
    lead_source_id: int
    plan_type_id: Optional[Union[int, float]]=None
    name: str
    phone: str
    email: Optional[str]=None
    address: Optional[str]=None
    pincode: Optional[str]=None
    source: str
    stage: str
    plan_interested: Optional[str]=None
    notes: Optional[str]=None
    lost_reason: Optional[str]=None
    converted_at_dt: Optional[Any]=None
    last_contacted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLeads(BaseModel):
    agent_id: Optional[Union[int, float]]=None
    lead_source_id: int
    plan_type_id: Optional[Union[int, float]]=None
    name: str
    phone: str
    email: Optional[str]=None
    address: Optional[str]=None
    pincode: Optional[str]=None
    source: str
    stage: str
    plan_interested: Optional[str]=None
    notes: Optional[str]=None
    lost_reason: Optional[str]=None
    converted_at_dt: Optional[Any]=None
    last_contacted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    agent_id: int
    lead_id: Optional[Union[int, float]]=None
    task_id: Optional[Union[int, float]]=None
    type: str
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    agent_id: int
    lead_id: Optional[Union[int, float]]=None
    task_id: Optional[Union[int, float]]=None
    type: str
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlanTypes(BaseModel):
    name: str
    speed_mbps: Optional[Union[int, float]]=None
    monthly_price: float
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadPlanTypes(BaseModel):
    name: str
    speed_mbps: Optional[Union[int, float]]=None
    monthly_price: float
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sales(BaseModel):
    lead_id: int
    agent_id: Optional[Union[int, float]]=None
    plan_type_id: Optional[Union[int, float]]=None
    customer_name: str
    phone: str
    address: Optional[str]=None
    pincode: Optional[str]=None
    plan_name: str
    plan_value: float
    subscription_status: str
    installation_date: Optional[str]=None
    activated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSales(BaseModel):
    lead_id: int
    agent_id: Optional[Union[int, float]]=None
    plan_type_id: Optional[Union[int, float]]=None
    customer_name: str
    phone: str
    address: Optional[str]=None
    pincode: Optional[str]=None
    plan_name: str
    plan_value: float
    subscription_status: str
    installation_date: Optional[str]=None
    activated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SourceSpendLogs(BaseModel):
    lead_source_id: int
    spend_month: str
    amount_spent: float
    recorded_by_agent_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSourceSpendLogs(BaseModel):
    lead_source_id: int
    spend_month: str
    amount_spent: float
    recorded_by_agent_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    lead_id: int
    agent_id: int
    title: str
    description: Optional[str]=None
    priority: str
    status: str
    due_date_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadTasks(BaseModel):
    lead_id: int
    agent_id: int
    title: str
    description: Optional[str]=None
    priority: str
    status: str
    due_date_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAgents(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    zone: Optional[str]=None
    is_active: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAgentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    zone: Optional[str]=None
    is_active: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTasks(BaseModel):
    lead_id: int = Field(...)
    agent_id: int = Field(...)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    priority: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    lead_id: Union[int, float] = Field(...)
    agent_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    priority: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSales(BaseModel):
    lead_id: Union[int, float] = Field(...)
    agent_id: Optional[Union[int, float]]=None
    plan_type_id: Optional[Union[int, float]]=None
    customer_name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    address: Optional[str]=None
    pincode: Optional[str]=None
    plan_name: str = Field(..., max_length=100)
    plan_value: Any = Field(...)
    subscription_status: str = Field(..., max_length=20)
    installation_date: Optional[str]=None
    activated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSalesId(BaseModel):
    id: str = Field(..., max_length=100)
    lead_id: Union[int, float] = Field(...)
    agent_id: Optional[Union[int, float]]=None
    plan_type_id: Optional[Union[int, float]]=None
    customer_name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    address: Optional[str]=None
    pincode: Optional[str]=None
    plan_name: str = Field(..., max_length=100)
    plan_value: Any = Field(...)
    subscription_status: str = Field(..., max_length=20)
    installation_date: Optional[str]=None
    activated_at_dt: Optional[str]=None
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



class PostLeadSources(BaseModel):
    name: str = Field(..., max_length=100)
    is_paid: Union[int, float] = Field(...)
    monthly_budget: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeadSourcesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    is_paid: Union[int, float] = Field(...)
    monthly_budget: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSourceSpendLogs(BaseModel):
    lead_source_id: Union[int, float] = Field(...)
    spend_month: str = Field(..., max_length=100)
    amount_spent: Any = Field(...)
    recorded_by_agent_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSourceSpendLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    lead_source_id: Union[int, float] = Field(...)
    spend_month: str = Field(..., max_length=100)
    amount_spent: Any = Field(...)
    recorded_by_agent_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeads(BaseModel):
    agent_id: Optional[Union[int, float]]=None
    lead_source_id: Union[int, float] = Field(...)
    plan_type_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    email: Optional[str]=None
    address: Optional[str]=None
    pincode: Optional[str]=None
    source: str = Field(..., max_length=50)
    stage: str = Field(..., max_length=30)
    plan_interested: Optional[str]=None
    notes: Optional[str]=None
    lost_reason: Optional[str]=None
    converted_at_dt: Optional[str]=None
    last_contacted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeadsId(BaseModel):
    id: str = Field(..., max_length=100)
    agent_id: Optional[Union[int, float]]=None
    lead_source_id: Union[int, float] = Field(...)
    plan_type_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    email: Optional[str]=None
    address: Optional[str]=None
    pincode: Optional[str]=None
    source: str = Field(..., max_length=50)
    stage: str = Field(..., max_length=30)
    plan_interested: Optional[str]=None
    notes: Optional[str]=None
    lost_reason: Optional[str]=None
    converted_at_dt: Optional[str]=None
    last_contacted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeadInteractions(BaseModel):
    lead_id: Union[int, float] = Field(...)
    agent_id: Union[int, float] = Field(...)
    interaction_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeadInteractionsId(BaseModel):
    id: str = Field(..., max_length=100)
    lead_id: Union[int, float] = Field(...)
    agent_id: Union[int, float] = Field(...)
    interaction_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    agent_id: Union[int, float] = Field(...)
    lead_id: Optional[Union[int, float]]=None
    task_id: Optional[Union[int, float]]=None
    type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    agent_id: Union[int, float] = Field(...)
    lead_id: Optional[Union[int, float]]=None
    task_id: Optional[Union[int, float]]=None
    type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlanTypes(BaseModel):
    name: str = Field(..., max_length=100)
    speed_mbps: Optional[Union[int, float]]=None
    monthly_price: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeadStageHistory(BaseModel):
    lead_id: Union[int, float] = Field(...)
    changed_by_agent_id: Optional[Union[int, float]]=None
    from_stage: Optional[str]=None
    to_stage: str = Field(..., max_length=30)
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeadStageHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    lead_id: Union[int, float] = Field(...)
    changed_by_agent_id: Optional[Union[int, float]]=None
    from_stage: Optional[str]=None
    to_stage: str = Field(..., max_length=30)
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlanTypesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    speed_mbps: Optional[Union[int, float]]=None
    monthly_price: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAgentsIdQueryParams(BaseModel):
    """Query parameter validation for get_agents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAgentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_agents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSalesIdQueryParams(BaseModel):
    """Query parameter validation for get_sales_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSalesIdQueryParams(BaseModel):
    """Query parameter validation for delete_sales_id"""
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


class GetLeadSourcesIdQueryParams(BaseModel):
    """Query parameter validation for get_lead_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeadSourcesIdQueryParams(BaseModel):
    """Query parameter validation for delete_lead_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSourceSpendLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_source_spend_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSourceSpendLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_source_spend_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeadsIdQueryParams(BaseModel):
    """Query parameter validation for get_leads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeadsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeadInteractionsIdQueryParams(BaseModel):
    """Query parameter validation for get_lead_interactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeadInteractionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_lead_interactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlanTypesIdQueryParams(BaseModel):
    """Query parameter validation for get_plan_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeadStageHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_lead_stage_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeadStageHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_lead_stage_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlanTypesIdQueryParams(BaseModel):
    """Query parameter validation for delete_plan_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
