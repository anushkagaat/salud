"""Main entry point for contract metadata extraction."""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from extractor import ContractExtractor


def main():
    """Extract metadata from all PDFs in input_pdfs folder."""
    
    # Load environment variables
    load_dotenv()
    
    # Check API key
    if not os.getenv("GROQ_API_KEY"):
        print("⚠️  WARNING: GROQ_API_KEY not set. Some fields will be incomplete.")
        print("Set your API key in .env file to enable full functionality.")
    
    # Setup paths
    input_dir = Path("input_pdfs")
    output_dir = Path("output_metadata")
    output_dir.mkdir(exist_ok=True)
    
    # Get all PDF files
    pdf_files = list(input_dir.glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {input_dir}")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s)")
    print("-" * 60)
    
    # Process each PDF
    extractor = ContractExtractor(use_llm=bool(os.getenv("OPENAI_API_KEY")))
    
    for pdf_file in pdf_files:
        print(f"\nProcessing: {pdf_file.name}")
        
        metadata = extractor.process_pdf(str(pdf_file))
        
        if metadata:
            # Save to JSON
            output_file = output_dir / f"{pdf_file.stem}_metadata.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(metadata.to_dict(), f, indent=2, ensure_ascii=False)
            
            print(f"✓ Saved to: {output_file}")
            print(f"  - Document: {metadata.document_name}")
            print(f"  - Payer: {metadata.payer_name}")
            print(f"  - Facility: {metadata.facility_name}")
            print(f"  - Effective Date: {metadata.effective_date}")
        else:
            print(f"✗ Failed to process {pdf_file.name}")
    
    print("\n" + "=" * 60)
    print("Extraction complete!")
    print(f"Results saved to: {output_dir}")


if __name__ == "__main__":
    main()
