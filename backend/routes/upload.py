from pathlib import Path
import shutil

from fastapi import APIRouter, UploadFile, File

from backend.services.pipeline_service import PipelineService

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...)
):

    #
    # Save uploaded PDF
    #

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    print()
    print("=" * 60)
    print("PDF UPLOADED")
    print("=" * 60)
    print(file.filename)
    print()

    #
    # Run Gemini Pipeline
    #

    pipeline = PipelineService()

    pipeline.process_pdf(
        pdf_path=str(file_path)
    )

    #
    # Response
    #

    return {

        "success": True,

        "filename": file.filename,

        "message": "Pipeline completed successfully."

    }