import json

from fastapi import APIRouter

from backend.core.settings import DOCUMENTS_DIR

from backend.models.document import (
    DocumentSummary,
    DocumentDetail,
    PageResponse,
)


router = APIRouter()




@router.get(
    "/documents",
    response_model=list[DocumentSummary],
)
def get_documents():

    documents = []

    if not DOCUMENTS_DIR.exists():
        return documents

    for document_dir in sorted(DOCUMENTS_DIR.iterdir()):

        if not document_dir.is_dir():
            continue

        metadata_file = document_dir / "document.json"

        if not metadata_file.exists():
            continue

        with open(
            metadata_file,
            "r",
            encoding="utf-8",
        ) as f:

            metadata = json.load(f)

        documents.append(metadata)

    return documents


@router.get(
    "/documents/{document_id}",
    response_model=DocumentDetail,
)
def get_document(document_id: str):

    document_dir = DOCUMENTS_DIR / document_id

    if not document_dir.exists():
        return {
            "error": "Document not found"
        }

    metadata_file = document_dir / "document.json"

    if not metadata_file.exists():
        return {
            "error": "Metadata not found"
        }

    with open(
        metadata_file,
        "r",
        encoding="utf-8",
    ) as f:

        metadata = json.load(f)

    return metadata


@router.get(
    "/documents/{document_id}/page/{page_number}",
    response_model=PageResponse,
)
def get_page(
    document_id: str,
    page_number: int,
):

    document_dir = DOCUMENTS_DIR / document_id

    if not document_dir.exists():
        return {
            "error": "Document not found"
        }

    metadata_file = document_dir / "document.json"

    if not metadata_file.exists():
        return {
            "error": "Metadata not found"
        }

    with open(
        metadata_file,
        "r",
        encoding="utf-8",
    ) as f:

        metadata = json.load(f)

    image_path = (
        document_dir
        / "final"
        / f"page_{page_number:03d}_final_boundaries.png"
    )

    if not image_path.exists():
        return {
            "error": "Page not found"
        }

    image_url = (
        f"/documents/{document_id}/final/"
        f"page_{page_number:03d}_final_boundaries.png"
    )

    return {

        "document_id": document_id,

        "pdf_name": metadata["pdf_name"],

        "page": page_number,

        "page_count": metadata["page_count"],

        "image": image_url,

    }