#!/usr/bin/env python3
"""01 - Sync extract example."""
from ziviola_extract import ZiviolaExtract, ValidationError, ZiviolaError

# Zero-config: reads ZIVIOLA_EXTRACT_API_KEY from environment
ziviola = ZiviolaExtract()

try:
    # Extract as Markdown (default)
    result = ziviola.extract("document.pdf")
    print("Markdown output:")
    print(result.to_text())

    # Extract as JSON
    json_result = ziviola.extract("document.pdf", output_format="json")
    data = json_result.to_json()
    print(f"Sections: {len(data.get('sections', []))}")
except ValidationError as e:
    print(f"Validation error: {e}")
except ZiviolaError as e:
    print(f"Error: {e}")
