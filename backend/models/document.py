from pydantic import BaseModel


class DocumentSummary(BaseModel):
    document_id: str
    pdf_name: str
    uploaded_at: str
    status: str
    page_count: int


class DocumentDetail(DocumentSummary):
    pass


class PageResponse(BaseModel):
    document_id: str
    pdf_name: str
    page: int
    page_count: int
    image: str