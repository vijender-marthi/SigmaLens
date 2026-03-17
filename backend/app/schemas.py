from datetime import datetime

from pydantic import BaseModel, Field


class TenantCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class TenantRead(BaseModel):
    id: int
    name: str
    created_at: datetime

    class Config:
        from_attributes = True


class ReportRead(BaseModel):
    dataset_id: int
    dataset_name: str
    row_count: int
    profile: dict
    kpis: list[dict]
    anomalies: list[dict]
    forecast: list[dict]
    summary: str


class DatasetRead(BaseModel):
    id: int
    tenant_id: int
    name: str
    row_count: int
    created_at: datetime

    class Config:
        from_attributes = True
