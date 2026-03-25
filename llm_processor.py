"""Groq-based extraction for complex fields."""

import json
import os
from typing import Dict, Any, Optional, List
from groq import Groq


class LLMProcessor:
    """Use Groq to extract and validate complex contract fields."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.client = Groq(api_key=api_key or os.getenv("GROQ_API_KEY"))
        self.model = "llama-3.3-70b-versatile"
    
    def extract_field(self, text: str, field_name: str, description: str = "") -> str:
        """Use LLM to extract a single field from text."""
        prompt = f"""Extract the {field_name} from the following contract text.
        
{description if description else f'Provide the value for {field_name}.'}

Contract Text:
---
{text[:3000]}
---

Respond with ONLY the extracted value, nothing else."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error extracting {field_name}: {e}")
            return ""
    
    def extract_list_field(self, text: str, field_name: str, description: str = "") -> List[str]:
        """Use LLM to extract a list field from text."""
        prompt = f"""Extract all items related to {field_name} from the following contract text.
        
{description if description else f'List all instances of {field_name}.'}

Contract Text:
---
{text[:3000]}
---

Respond with a JSON array of strings. Example: ["item1", "item2", "item3"]
Return ONLY the JSON array, no other text."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            response_text = response.choices[0].message.content.strip()
            
            # Try to parse JSON array
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                # If not valid JSON, split by newlines or commas
                return [item.strip() for item in response_text.split('\n') if item.strip()]
        except Exception as e:
            print(f"Error extracting {field_name}: {e}")
            return []
    
    def validate_extraction(self, data: Dict[str, Any], text: str) -> Dict[str, Any]:
        """Validate extracted data and fill in missing fields using LLM."""
        
        missing_fields = [k for k, v in data.items() if not v or v == [] or v == {}]
        
        if not missing_fields:
            return data
        
        prompt = f"""Review the extracted contract data and the original text. 
Fill in any missing fields marked with [MISSING] using information from the text.

Original Text (first 2000 chars):
---
{text[:2000]}
---

Current Extracted Data:
---
{json.dumps(data, indent=2)}
---

Missing fields to fill: {', '.join(missing_fields)}

Respond with ONLY valid JSON containing the complete data with missing fields filled in."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=1500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            response_text = response.choices[0].message.content.strip()
            
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                print("Could not parse LLM validation response")
                return data
        except Exception as e:
            print(f"Error validating extraction: {e}")
            return data
