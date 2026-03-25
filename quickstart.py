"""
Quick start and demo script for contract extraction.
Run this to verify your setup and see the tool in action.
"""

import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv


def check_setup():
    """Verify the project is properly set up."""
    print("🔍 Checking setup...\n")
    
    # Check Python version
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ required")
        return False
    print("✓ Python version OK")
    
    # Check required files
    required_files = [
        'main.py',
        'extractor.py',
        'pdf_extractor.py',
        'llm_processor.py',
        'data_models.py',
        'requirements.txt'
    ]
    
    for file in required_files:
        if Path(file).exists():
            print(f"✓ {file} found")
        else:
            print(f"❌ {file} missing")
            return False
    
    # Check input directory
    if Path('input_pdfs').exists():
        pdf_count = len(list(Path('input_pdfs').glob('*.pdf')))
        print(f"✓ input_pdfs/ found ({pdf_count} PDFs)")
    else:
        print("❌ input_pdfs/ directory missing")
        return False
    
    # Check output directory
    if Path('output_metadata').exists():
        print("✓ output_metadata/ directory exists")
    else:
        print("❌ output_metadata/ directory missing")
        return False
    
    # Check .env file
    load_dotenv()
    api_key = os.getenv('GROQ_API_KEY')
    
    if api_key and api_key != 'your_groq_api_key_here':
        print("✓ Groq API key configured")
    else:
        print("⚠️  Groq API key NOT configured (tool will work with limited features)")
    
    return True


def show_sample_data():
    """Show sample output for reference."""
    print("\n📋 Sample Output Structure:\n")
    
    sample_data = {
        "document_name": "HMC Payment Appendix 04.01.2024",
        "payer_name": "Health Maintenance Company",
        "facility_name": "Community Medical Center",
        "effective_date": "04.01.2024",
        "contract_terms": "Annual agreement with automatic renewal",
        "reimbursement_methodologies": [
            "Per diem reimbursement",
            "Fee-for-service for outpatient"
        ],
        "fee_schedules": [
            {
                "service": "Hospital admission",
                "fee": "$2,500 per day"
            }
        ],
        "exceptions_and_carve_outs": [
            "Cosmetic procedures excluded",
            "Experimental treatments not covered"
        ],
        "special_provisions": [
            "Volume discounts apply for >1000 cases/year",
            "Price increases capped at 3% annually"
        ],
        "timely_filing_deadlines": [
            "Claims must be submitted within 180 days of service",
            "Appeals must be filed within 365 days"
        ],
        "authorization_requirements": [
            "Pre-authorization required for elective surgery",
            "Inpatient stays must be approved before admission"
        ]
    }
    
    print(json.dumps(sample_data, indent=2))
    print("\n✓ Complete sample output will be saved to output_metadata/ folder")


def main():
    """Run setup check and demo."""
    print("=" * 60)
    print("Contract Metadata Extraction Tool - Setup Check")
    print("=" * 60 + "\n")
    
    if check_setup():
        print("\n" + "=" * 60)
        print("✓✓✓ Setup is complete! ✓✓✓")
        print("=" * 60)
        
        show_sample_data()
        
        print("\n" + "=" * 60)
        print("Next Steps:")
        print("=" * 60)
        print("1. Make sure OpenAI API key is in .env file")
        print("2. Verify PDFs are in input_pdfs/ folder")
        print("3. Run:  python main.py")
        print("\nResults will be saved to output_metadata/")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ Setup incomplete. Please check the errors above.")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
