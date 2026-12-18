import re
import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..auth import require_instructor
from ..config import DATASETS_DIR, MAX_CSV_UPLOAD_BYTES
from ..database import get_db
from ..models import Dataset, User

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])


@router.get("")
def list_datasets(db: Session = Depends(get_db)):
    datasets = db.query(Dataset).order_by(Dataset.id).all()
    return [
        {
            "id": d.id,
            "slug": d.slug,
            "name": d.name,
            "description": d.description,
            "filename": d.filename,
            "task_type": d.task_type,
            "row_count": d.row_count,
            "col_count": d.col_count,
            "target_column": d.target_column,
            "source_note": d.source_note,
        }
        for d in datasets
    ]


@router.get("/{slug}")
def get_dataset_detail(slug: str, db: Session = Depends(get_db)):
    ds = db.query(Dataset).filter(Dataset.slug == slug).first()
    if not ds:
        raise HTTPException(status_code=404, detail="Không tìm thấy bộ dữ liệu.")
    csv_path = DATASETS_DIR / ds.filename
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Tệp dữ liệu CSV không tồn tại trên hệ thống.")

    df = pd.read_csv(csv_path)
    preview_rows = df.head(20).replace({np.nan: None}).to_dict(orient="records")

    columns_info = []
    histograms = {}
    for col in df.columns:
        series = df[col]
        is_num = bool(pd.api.types.is_numeric_dtype(series))
        col_meta = {
            "name": str(col),
            "dtype": str(series.dtype),
            "is_numeric": is_num,
            "missing": int(series.isna().sum()),
            "unique": int(series.nunique(dropna=True)),
        }
        if is_num:
            clean = series.dropna().astype(float)
            if len(clean) > 0:
                col_meta["mean"] = round(float(clean.mean()), 3)
                col_meta["std"] = round(float(clean.std()), 3)
                col_meta["min"] = round(float(clean.min()), 3)
                col_meta["max"] = round(float(clean.max()), 3)
                counts, edges = np.histogram(clean.to_numpy(), bins=min(10, max(4, clean.nunique())))
                histograms[str(col)] = [
                    {
                        "bin": f"{edges[i]:.1f}–{edges[i+1]:.1f}",
                        "count": int(counts[i]),
                    }
                    for i in range(len(counts))
                ]
        else:
            vc = series.astype(str).value_counts().head(8)
            histograms[str(col)] = [{"bin": str(k), "count": int(v)} for k, v in vc.items()]
        columns_info.append(col_meta)

    return {
        "id": ds.id,
        "slug": ds.slug,
        "name": ds.name,
        "description": ds.description,
        "filename": ds.filename,
        "task_type": ds.task_type,
        "row_count": len(df),
        "col_count": len(df.columns),
        "target_column": ds.target_column,
        "source_note": ds.source_note,
        "columns": columns_info,
        "preview": preview_rows,
        "histograms": histograms,
    }


@router.get("/{slug}/download")
def download_dataset(slug: str, db: Session = Depends(get_db)):
    ds = db.query(Dataset).filter(Dataset.slug == slug).first()
    if not ds:
        raise HTTPException(status_code=404, detail="Không tìm thấy bộ dữ liệu.")
    csv_path = DATASETS_DIR / ds.filename
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Tệp CSV không tồn tại.")
    return FileResponse(path=str(csv_path), filename=ds.filename, media_type="text/csv")


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    slug: str = Form(...),
    name: str = Form(...),
    description: str = Form(...),
    task_type: str = Form("classification"),
    target_column: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    instructor: User = Depends(require_instructor),
):
    clean_slug = re.sub(r"[^a-zA-Z0-9_-]", "_", slug.strip().lower())
    if not clean_slug:
        raise HTTPException(status_code=400, detail="Slug không hợp lệ.")
    if db.query(Dataset).filter(Dataset.slug == clean_slug).first():
        raise HTTPException(status_code=400, detail="Slug dữ liệu đã tồn tại.")

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Chỉ chấp nhận tệp định dạng .csv.")

    raw = await file.read()
    if len(raw) > MAX_CSV_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Dung lượng tệp vượt quá giới hạn {MAX_CSV_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )
    if len(raw) == 0:
        raise HTTPException(status_code=400, detail="Tệp CSV rỗng.")
    filename = f"{clean_slug}.csv"
    save_path = DATASETS_DIR / filename
    save_path.write_bytes(raw)
    try:
        df = pd.read_csv(save_path)
        if df.empty or len(df.columns) == 0:
            raise ValueError("Tệp CSV trống.")
    except Exception as exc:
        save_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"Tệp CSV không hợp lệ: {exc}") from exc

    ds = Dataset(
        slug=clean_slug,
        name=name.strip(),
        description=description.strip(),
        filename=filename,
        task_type=task_type,
        row_count=int(len(df)),
        col_count=int(len(df.columns)),
        target_column=target_column.strip(),
        source_note="Giảng viên tải lên",
        created_by=instructor.id,
    )
    db.add(ds)
    db.commit()
    db.refresh(ds)
    return {
        "id": ds.id,
        "slug": ds.slug,
        "name": ds.name,
        "row_count": ds.row_count,
        "col_count": ds.col_count,
    }


@router.delete("/{dataset_id}")
def delete_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail="Không tìm thấy bộ dữ liệu.")
    (DATASETS_DIR / ds.filename).unlink(missing_ok=True)
    db.delete(ds)
    db.commit()
    return {"message": "Đã xóa bộ dữ liệu."}
