# Contract Metadata Extraction Tool

This tool extracts structured metadata from contract PDFs using a hybrid approach:
- **Text extraction** via pdfplumber for native PDFs
- **OCR support** for scanned/image-based contracts (optional)
- **LLM enhancement** via Groq for intelligent field extraction
- **Reimbursement analysis** framework for Phase 2 underpayment/overpayment detection

## Part of Salud Revenue Partners RCM Initiative

This tool implements **Phase 1: Contract Ingestion & Structured Extraction Prototype** of the Salud Revenue Partners project, with groundwork for Phase 2 reimbursement intelligence analysis.

## Extracted Fields

### Required Fields
- `document_name` - Name of the contract document
- `payer_name` - Health plan/insurance company name
- `facility_name` - Healthcare provider/facility name
- `effective_date` - Contract start date
- `contract_terms` - Overall terms and duration
- `reimbursement_methodologies` - How payments are calculated (per diem, FFS, etc.)
- `fee_schedules` - Service fees and rates
- `exceptions_and_carve_outs` - Excluded services
- `special_provisions` - Special terms and conditions
- `timely_filing_deadlines` - Claim submission deadlines
- `authorization_requirements` - Pre-auth requirements

### Helper Fields
- `source_sections` - Referenced sections in the document
- `raw_evidence` - Supporting metadata and statistics

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Groq API Key

Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key_here
```

Or use the provided template:
```bash
cp .env.example .env
# Edit .env and add your Groq API key
```

To get an API key:
1. Go to https://console.groq.com/keys
2. Create a new API key
3. Add it to your `.env` file

### 3. Optional: Enable OCR for Scanned Documents

To process scanned PDF contracts, install OCR support:

**Step 1: Install Python OCR Library**
```bash
pip install pytesseract pillow
```

**Step 2: Install Tesseract OCR Engine**

- **Windows**: Download from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
- **macOS**: `brew install tesseract`
- **Linux**: `apt-get install tesseract-ocr`

**Step 3: Configure (Windows only)**
Add to your Python code:
```python
import pytesseract
pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

Once installed, OCR will automatically activate for scanned documents.

### 3. Add PDF Files

Place your contract PDFs in the `input_pdfs/` folder:
```
input_pdfs/
├── Contract1.pdf
├── Contract2.pdf
└── ...
```

## Usage

### Run Extraction
```bash
python main.py
```

### Output

Results are saved as JSON files in `output_metadata/`:
```
output_metadata/
├── Contract1_metadata.json
├── Contract2_metadata.json
└── ...
```

Each JSON file contains the extracted metadata in this format:
```json
{
  "document_name": "HMC Payment Appendix",
  "payer_name": "Health Maintenance Company",
  "facility_name": "Community Medical Center",
  "effective_date": "04.01.2024",
  "contract_terms": "Annual agreement with renewal options",
  "reimbursement_methodologies": [
    "per diem",
    "fee-for-service"
  ],
  "fee_schedules": [...],
  "exceptions_and_carve_outs": [...],
  "special_provisions": [...],
  "timely_filing_deadlines": [...],
  "authorization_requirements": [...],
  "source_sections": [...],
  "raw_evidence": {...}
}
```

## Architecture

### Core Modules

- **`pdf_extractor.py`** - PDF text extraction with OCR support for scanned documents
- **`llm_processor.py`** - Groq LLM integration for complex field extraction
- **`extractor.py`** - Main orchestration logic combining text extraction + LLM processing
- **`data_models.py`** - Pydantic models for metadata validation
- **`reimbursement_analyzer.py`** - Phase 2: Reimbursement intelligence and payment analysis (framework)
- **`main.py`** - CLI entry point

### Extraction Strategy

Each field uses a hybrid approach:
1. **Rule-based extraction first** - Fast, efficient regex patterns
2. **LLM fallback** - For ambiguous or unstructured data
3. **Validation** - Ensures required fields are populated

### Phase 2: Reimbursement Analysis (Framework)

The `reimbursement_analyzer.py` module provides a framework for Phase 2 capabilities:

```python
from reimbursement_analyzer import ReimbursementAnalyzer

# Analyze extracted contract data
analyzer = ReimbursementAnalyzer(metadata.to_dict())

# Get validation warnings
warnings = analyzer.validate_reimbursement_logic()

# Identify underpayment risks
risks = analyzer.identify_underpayment_risks()

# Generate comprehensive report
report = analyzer.generate_reimbursement_report()
```

This framework supports:
- Reimbursement logic validation
- Underpayment/overpayment risk identification
- Authorization requirements analysis
- Comprehensive reporting

## Customization

### Modify Extraction Rules

Edit extractor methods in `extractor.py` to add custom patterns:

```python
def extract_payer_name(self) -> str:
    patterns = [
        r'Your custom pattern here',
    ]
    # ... rest of method
```

### Add New Fields

1. Update `ContractMetadata` in `data_models.py`
2. Add extraction method in `extractor.py`
3. Call method in `process_pdf()`

### Use Different LLM

To switch to a different provider, update `llm_processor.py`:
```python
# Example: Switch to OpenAI
from openai import OpenAI
self.client = OpenAI(api_key=api_key)
self.model = "gpt-4o-mini"
```

Available Groq models:
- `mixtral-8x7b-32768` (default)
- `llama-3-70b-8192`
- `llama-3-8b-8192`
- `gemma-7b-it`

## Troubleshooting

- **API errors**: Verify GROQ_API_KEY is set correctly in `.env`
- **PDF parsing issues**: 
  - Check if PDF is password-protected
  - For scanned PDFs, install OCR support (see Setup section)
- **OCR not working**: 
  - Verify pytesseract is installed: `pip install pytesseract`
  - Verify Tesseract OCR engine is installed (see Setup section)
  - Check Tesseract path on Windows
- **Missing fields**: Try adding custom regex patterns in `config.py`
- **Rate limits**: Groq has generous rate limits; increase max_tokens if needed

## Project Scope & Compliance

This project implements the **Salud Revenue Partners Contract Extraction & Reimbursement Intelligence** initiative.

**Phase 1 Status**: ✓ Core extraction engine complete  
**Phase 2 Status**: Framework provided (reimbursement_analyzer.py)

See [COMPLIANCE_AUDIT.md](COMPLIANCE_AUDIT.md) for detailed scope alignment and status.

## Cost Considerations

Groq API calls are affordable and fast. To minimize usage:
- Use rule-based extraction (free) for simple fields
- LLM fallback only for complex/ambiguous fields
- Set `use_llm=False` in `ContractExtractor` for text-only extraction
- Implement caching/memoization for repeated processing
