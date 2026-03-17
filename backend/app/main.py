from io import StringIO

import pandas as pd
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Dataset, InsightReport, Tenant
from .pipeline import run_pipeline
from .schemas import DatasetRead, ReportRead, TenantCreate, TenantRead

app = FastAPI(title="SigmaLens API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/v1/tenants", response_model=TenantRead)
def create_tenant(payload: TenantCreate, db: Session = Depends(get_db)):
    existing = db.query(Tenant).filter(Tenant.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Tenant name already exists")

    tenant = Tenant(name=payload.name)
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


@app.get("/api/v1/tenants", response_model=list[TenantRead])
def list_tenants(db: Session = Depends(get_db)):
    return db.query(Tenant).order_by(Tenant.created_at.desc()).all()


@app.post("/api/v1/tenants/{tenant_id}/datasets", response_model=DatasetRead)
async def upload_dataset(tenant_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    tenant = db.get(Tenant, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Dataset file is empty")

    try:
        df = pd.read_csv(StringIO(content.decode("utf-8")))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Unable to parse CSV: {exc}")

    if df.empty:
        raise HTTPException(status_code=400, detail="CSV has no rows")

    pipeline_result = run_pipeline(df)

    dataset = Dataset(
        tenant_id=tenant.id,
        name=file.filename or "dataset.csv",
        row_count=int(len(df)),
        payload=df.fillna("").to_dict(orient="records"),
    )
    db.add(dataset)
    db.flush()

    report = InsightReport(
        dataset_id=dataset.id,
        profile=pipeline_result["profile"],
        kpis=pipeline_result["kpis"],
        anomalies=pipeline_result["anomalies"],
        forecast=pipeline_result["forecast"],
        summary=pipeline_result["summary"],
    )
    db.add(report)
    db.commit()
    db.refresh(dataset)
    return dataset


@app.get("/api/v1/datasets/{dataset_id}/report", response_model=ReportRead)
def get_report(dataset_id: int, db: Session = Depends(get_db)):
    dataset = db.get(Dataset, dataset_id)
    if not dataset or not dataset.report:
        raise HTTPException(status_code=404, detail="Report not found")

    return ReportRead(
        dataset_id=dataset.id,
        dataset_name=dataset.name,
        row_count=dataset.row_count,
        profile=dataset.report.profile,
        kpis=dataset.report.kpis,
        anomalies=dataset.report.anomalies,
        forecast=dataset.report.forecast,
        summary=dataset.report.summary,
    )


@app.delete("/api/v1/datasets/{dataset_id}")
def delete_dataset(dataset_id: int, db: Session = Depends(get_db)):
    dataset = db.get(Dataset, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    db.delete(dataset)
    db.commit()
    return {"message": f"Dataset {dataset_id} deleted"}
