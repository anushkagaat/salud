"""
Configuration for contract metadata extraction.
Customize extraction behavior and LLM settings here.
"""

# LLM Settings
USE_LLM = True
LLM_MODEL = "llama-3.3-70b-versatile"  # Production model: See https://console.groq.com/docs/models
LLM_MAX_TOKENS = 1500
LLM_TEMPERATURE = 0.3  # Lower = more deterministic, Higher = more creative

# Text Extraction Settings
MAX_TEXT_FOR_LLM = 3000  # Truncate text to save tokens
EXTRACT_TABLES = True
EXTRACT_IMAGES = False  # Requires additional dependencies

# Extraction Strategy
STRATEGIES = {
    'payer_name': 'hybrid',      # 'rule-based', 'llm', or 'hybrid'
    'facility_name': 'hybrid',
    'effective_date': 'rule-based',
    'contract_terms': 'hybrid',
    'reimbursement_methodologies': 'hybrid',
    'fee_schedules': 'hybrid',
    'exceptions_and_carve_outs': 'hybrid',
    'special_provisions': 'hybrid',
    'timely_filing_deadlines': 'hybrid',
    'authorization_requirements': 'hybrid',
}

# Regex Patterns for Rule-Based Extraction
CUSTOM_PATTERNS = {
    'payer_name': [
        r'(?:PAYER|Health Plan|Insurance Company|Payer):\s*([^\n]+)',
        r'(?:Agreement with|between)\s+([A-Z\s]+?)\s+and',
    ],
    'facility_name': [
        r'(?:FACILITY|Provider|Hospital):\s*([^\n]+)',
        r'(?:Hospital|Facility):\s*([A-Z\s]+?)(?:\n|,)',
    ],
    'effective_date': [
        r'(?:effective|begins|commences|start).*?(\d{1,2}/\d{1,2}/\d{4})',
        r'as of\s+(\w+\s+\d{1,2},?\s+\d{4})',
    ],
}

# Output Settings
OUTPUT_FORMAT = 'json'  # Options: 'json', 'csv', 'both'
INCLUDE_RAW_EVIDENCE = True
INCLUDE_SOURCE_SECTIONS = True
PRETTY_PRINT_JSON = True

# Validation Settings
REQUIRED_FIELDS_MIN = 8  # Minimum required fields that must be non-empty
VALIDATE_DATES = True
VALIDATE_URLS = False

# Logging
VERBOSE = True
LOG_FILE = 'extraction.log'
