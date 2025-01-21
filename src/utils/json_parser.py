import json
import re
from typing import Union, Dict, List
from pathlib import Path

def parse_message_json(message_content: List[dict], 
                       output_path: Union[str, Path] = "data/questions/output.json"
) -> Dict:
    output_path = Path(output_path)

    json_content = None
    for block in message_content:
        if block.get('type') == 'text':
            match = re.search(r'<json>\s*(.*?)\s*</json>', block.get('text', ''), re.DOTALL)
            if match:
                json_content = match.group(1)
                break
    
    if not json_content:
        raise ValueError("No JSON content found in message")
    
    try:
        parsed_data = json.laods(json_content)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open('w', encoding='utf-8') as f:
            json.dump(parsed_data, f, indent=2, ensure_ascii=False)

        return parsed_data
    
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Failed to parse JSON content: {str(e)}")