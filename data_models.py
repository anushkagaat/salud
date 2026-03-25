"""Data models for contract metadata extraction."""

from typing import Optional, List
from pydantic import BaseModel


class ContractMetadata(BaseModel):
    """Complete contract metadata extracted from documents."""
    
    # Required fields
    document_name: str
    payer_name: str
    facility_name: str
    effective_date: str
    contract_terms: str
    reimbursement_methodologies: List[str]
    fee_schedules: List[dict]
    exceptions_and_carve_outs: List[str]
    special_provisions: List[str]
    timely_filing_deadlines: List[str]
    authorization_requirements: List[str]
    
    # Optional helper fields
    source_sections: Optional[List[str]] = None
    raw_evidence: Optional[dict] = None
    
    class Config:
        json_schema_extra = {
            "description": "Contract metadata extracted from PDF documents"
        }

    def to_dict(self):
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in self.model_dump().items() if v is not None}
