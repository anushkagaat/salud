# Contract Metadata Extraction Tool

This tool extracts structured metadata from contract PDFs using a hybrid approach:
- **Text extraction** via pdfplumber for structured data
- **LLM enhancement** via Groq for intelligent field extraction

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

- **`pdf_extractor.py`** - Low-level PDF text and table extraction
- **`llm_processor.py`** - OpenAI integration for complex field extraction
- **`extractor.py`** - Main logic combining text extraction + LLM processing
- **`data_models.py`** - Pydantic models for metadata validation
- **`main.py`** - CLI entry point

### Extraction Strategy

Each field uses a hybrid approach:
1. **Rule-based extraction first** - Fast, efficient regex patterns
2. **LLM fallback** - For ambiguous or unstructured data
3. **Validation** - Ensures required fields are populated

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

- **API errors**: Verify OPENAI_API_KEY is set correctly
- **PDF parsing issues**: Check if PDF is password-protected or scanned
- **Missing fields**: Try adding custom regex patterns for your specific contracts
- **Rate limits**: OpenAI has usage limits; implement backoff/retry logic if needed

## Cost Considerations

Groq API calls are very affordable and fast. To minimize usage:
- Use only for complex fields (rule-based extraction is free)
- Set `use_llm=False` in `ContractExtractor` for text-only extraction
- Implement caching/memoization for repeated processing
