"""Main extraction orchestrator combining text and LLM extraction."""

import os
import json
import re
from pathlib import Path
from typing import Optional, List, Dict, Any
from pdf_extractor import PDFExtractor
from llm_processor import LLMProcessor
from data_models import ContractMetadata


class ContractExtractor:
    """Orchestrate extraction of contract metadata from PDFs."""
    
    def __init__(self, use_llm: bool = True):
        self.pdf_extractor = None
        self.llm_processor = LLMProcessor() if use_llm else None
        self.use_llm = use_llm
        self.text = ""
        self.tables = []
    
    def extract_document_name(self) -> str:
        """Extract document name from filename or PDF metadata."""
        if self.pdf_extractor:
            metadata = self.pdf_extractor.get_pdf_metadata()
            if metadata.get('Title'):
                return metadata['Title']
        return Path(self.pdf_extractor.pdf_path).stem if self.pdf_extractor else ""
    
    def extract_payer_name(self) -> str:
        """Extract payer name - typically appears early in document."""
        
        # Rule-based extraction
        patterns = [
            r'(?:PAYER|Health Plan|Insurance Company|Payer):\s*([^\n]+)',
            r'(?:Agreement with|Agreement between).+?and\s+([A-Z\s]+?)(?:\n|,)',
        ]
        
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            if matches:
                return matches[0].strip()
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_field(
                self.text,
                "payer_name",
                "Usually the health plan or insurance company name"
            )
        
        return "[MISSING]"
    
    def extract_facility_name(self) -> str:
        """Extract facility/provider name."""
        
        # Rule-based extraction
        patterns = [
            r'(?:FACILITY|Provider|Hospital|Facility):\s*([^\n]+)',
            r'(?:This agreement is between|Provider|Facility):\s*([A-Z\s]+?)(?:\n|,)',
        ]
        
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            if matches:
                return matches[0].strip()
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_field(
                self.text,
                "facility_name",
                "The healthcare facility or provider name"
            )
        
        return "[MISSING]"
    
    def extract_effective_date(self) -> str:
        """Extract effective date of the contract."""
        
        # Rule-based extraction
        dates = self.pdf_extractor.extract_dates()
        
        if dates:
            # Look for "effective" date keyword
            text_lower = self.text.lower()
            for date in dates:
                for keyword in ['effective', 'begins', 'commences', 'start']:
                    pattern = rf'{keyword}[^.]*?{re.escape(date)}'
                    if re.search(pattern, text_lower, re.IGNORECASE):
                        return date
            
            # Return first date found as fallback
            return dates[0]
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_field(
                self.text,
                "effective_date",
                "The start/effective date of the contract"
            )
        
        return "[MISSING]"
    
    def extract_contract_terms(self) -> str:
        """Extract overall contract terms and duration."""
        
        # Look for contract duration/term
        patterns = [
            r'(?:Term|Duration).*?(?:is|for|of).*?(\d+)\s*(?:year|month)',
            r'(?:This agreement|Contract).*?(?:is effective for|term is).*?([^\n]+)',
        ]
        
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            if matches:
                return matches[0].strip()
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_field(
                self.text,
                "contract_terms",
                "The overall terms and conditions of the contract including duration and renewal terms"
            )
        
        return "[MISSING]"
    
    def extract_reimbursement_methodologies(self) -> List[str]:
        """Extract reimbursement methodologies (per diem, fee-for-service, etc.)."""
        
        # Rule-based extraction
        patterns = [
            r'(?:reimbursement|payment).*?(?:methodology|method|basis)[:\s]*([^\n]+)',
            r'(?:per diem|fee-for-service|capitation|bundled|DRG|RBRVS)',
        ]
        
        methods = []
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            methods.extend(matches)
        
        if methods:
            return list(set([m.strip() for m in methods if m.strip()]))
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_list_field(
                self.text,
                "reimbursement_methodologies",
                "How payments are calculated (per diem, fee-for-service, capitation, bundled, etc.)"
            )
        
        return []
    
    def extract_fee_schedules(self) -> List[dict]:
        """Extract fee schedule information."""
        
        fee_schedules = []
        
        # Try to extract from tables first
        for table in self.tables:
            # Look for tables with fee/rate columns
            if table and len(table) > 1:
                headers = table[0]
                headers_str = str(headers).lower()
                if any(keyword in headers_str for keyword in ['fee', 'rate', 'price', 'amount', 'cost']):
                    fee_schedules.append({
                        'type': 'table',
                        'headers': headers,
                        'rows': table[1:5]  # First 5 data rows
                    })
        
        if fee_schedules:
            return fee_schedules
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            result = self.llm_processor.extract_field(
                self.text,
                "fee_schedules",
                "Extract fee schedule information including service types and amounts"
            )
            if result and result != "[MISSING]":
                try:
                    return json.loads(result)
                except:
                    return [{"description": result}]
        
        return []
    
    def extract_exceptions_and_carve_outs(self) -> List[str]:
        """Extract exceptions and carve-outs from contract."""
        
        # Rule-based extraction
        patterns = [
            r'(?:exceptions?|carve.?out|excluded?)[:\s]*([^\n]+)',
            r'(?:NOT covered|NOT reimbursed|NOT included)[:\s]*([^\n]+)',
        ]
        
        exceptions = []
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            exceptions.extend(matches)
        
        if exceptions:
            return list(set([e.strip() for e in exceptions if e.strip()]))
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_list_field(
                self.text,
                "exceptions_and_carve_outs",
                "Services or items that are excluded from coverage or reimbursement"
            )
        
        return []
    
    def extract_special_provisions(self) -> List[str]:
        """Extract special provisions and conditions."""
        
        # Rule-based extraction
        patterns = [
            r'(?:Special Provision|Additional Provision|Note)[:\s]*([^\n]+)',
            r'(?:provided that|on condition that|subject to)[:\s]*([^\n]+)',
        ]
        
        provisions = []
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            provisions.extend(matches)
        
        if provisions:
            return list(set([p.strip() for p in provisions if p.strip()]))
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_list_field(
                self.text,
                "special_provisions",
                "Special conditions, modifications, or additional requirements"
            )
        
        return []
    
    def extract_timely_filing_deadlines(self) -> List[str]:
        """Extract timely filing deadline requirements."""
        
        # Rule-based extraction
        patterns = [
            r'(?:timely filing|filing deadline|file within|submit within)[:\s]*([^\n]+)',
            r'(?:days|years).*?(?:of service|from discharge|from date)',
        ]
        
        deadlines = []
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            deadlines.extend(matches)
        
        if deadlines:
            return list(set([d.strip() for d in deadlines if d.strip()]))
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_list_field(
                self.text,
                "timely_filing_deadlines",
                "Requirements for submitting claims within specific timeframes"
            )
        
        return []
    
    def extract_authorization_requirements(self) -> List[str]:
        """Extract authorization/pre-authorization requirements."""
        
        # Rule-based extraction
        patterns = [
            r'(?:authorization|pre-authorization|certification|approval)[:\s]*([^\n]+)',
            r'(?:must obtain|requires|prior approval)[:\s]*([^\n]+)',
        ]
        
        requirements = []
        for pattern in patterns:
            matches = self.pdf_extractor.search_text(pattern)
            requirements.extend(matches)
        
        if requirements:
            return list(set([r.strip() for r in requirements if r.strip()]))
        
        # Use LLM if available
        if self.use_llm and self.llm_processor:
            return self.llm_processor.extract_list_field(
                self.text,
                "authorization_requirements",
                "Services or procedures that require prior authorization or approval"
            )
        
        return []
    
    def process_pdf(self, pdf_path: str) -> Optional[ContractMetadata]:
        """Extract all metadata from a PDF file."""
        
        try:
            # Initialize PDF extractor
            self.pdf_extractor = PDFExtractor(pdf_path)
            self.text = self.pdf_extractor.extract_text()
            self.tables = self.pdf_extractor.extract_tables()
            
            if not self.text:
                print(f"No text extracted from {pdf_path}")
                return None
            
            # Extract all fields
            metadata = ContractMetadata(
                document_name=self.extract_document_name(),
                payer_name=self.extract_payer_name(),
                facility_name=self.extract_facility_name(),
                effective_date=self.extract_effective_date(),
                contract_terms=self.extract_contract_terms(),
                reimbursement_methodologies=self.extract_reimbursement_methodologies(),
                fee_schedules=self.extract_fee_schedules(),
                exceptions_and_carve_outs=self.extract_exceptions_and_carve_outs(),
                special_provisions=self.extract_special_provisions(),
                timely_filing_deadlines=self.extract_timely_filing_deadlines(),
                authorization_requirements=self.extract_authorization_requirements(),
                source_sections=self.find_source_sections(),
                raw_evidence=self.compile_raw_evidence(),
            )
            
            return metadata
        
        except Exception as e:
            print(f"Error processing {pdf_path}: {e}")
            return None
    
    def find_source_sections(self) -> List[str]:
        """Find and reference source sections from the document."""
        sections = []
        
        # Look for common section headers
        patterns = [
            r'^(?:Section|§|Article|Part|Chapter)\s+[\d\w\.]+[:\s]*([^\n]+)',
            r'^[A-Z][A-Z\s]+$',  # All caps lines likely to be headers
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.MULTILINE)
            sections.extend(matches[:10])  # Limit to first 10
        
        return list(set(sections)) if sections else None
    
    def compile_raw_evidence(self) -> Optional[Dict[str, Any]]:
        """Compile raw evidence and supporting data."""
        
        return {
            'total_pages': len(self.tables),
            'tables_found': len(self.tables),
            'text_length': len(self.text),
            'dates_found': self.pdf_extractor.extract_dates()[:5],
        } if self.pdf_extractor else None
