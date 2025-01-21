import json
import re
import uuid
from typing import Union, Dict
from pathlib import Path

def parse_message_json(message_content: str, 
                       output_dir: Union[str, Path] = "."
) -> Dict:
    
    output_dir = Path(output_dir)

    file_uuid = str(uuid.uuid4())
    filename = f"maths_grade12_p1_{file_uuid}.json"
    output_path = output_dir / filename

    json_content = None

    match = re.search(r'<json>\s*(.*?)\s*</json>', message_content, re.DOTALL)
    if match:
        json_content = match.group(1)
    
    if not json_content:
        raise ValueError("No JSON content found in message")
    
    try:
        parsed_data = json.loads(json_content)

        output_dir.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open('w', encoding='utf-8') as f:
            json.dump(parsed_data, f, indent=2, ensure_ascii=False)

        return parsed_data
    
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Failed to parse JSON content: {str(e)}")