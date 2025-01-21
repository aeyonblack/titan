import json
from enum import Enum
from typing import Any, List
from pydantic import BaseModel

from model.model import *

class EnhancedJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle Pydantic models and Enums"""
    def default(self, obj: Any) -> Any:
        if isinstance(obj, BaseModel):
            return obj.model_dump()
        if isinstance(obj, Enum):
            return obj.value
        return super().default(obj)

def convert_to_json(data: BaseModel | List[BaseModel], indent: int = 2) -> str:
    """
    Convert Pydantic models to properly formatted JSON string.
    
    Args:
        data: A single Pydantic model or list of models to convert
        indent: Number of spaces for JSON indentation (default: 2)
    
    Returns:
        str: Formatted JSON string
    """
    return json.dumps(data, cls=EnhancedJSONEncoder, indent=indent)

def save_to_json_file(data: BaseModel | List[BaseModel], 
                      filepath: str, 
                      indent: int = 2) -> None:
    """
    Save Pydantic models to a JSON file.
    
    Args:
        data: A single Pydantic model or list of models to save
        filepath: Path to the output JSON file
        indent: Number of spaces for JSON indentation (default: 2)
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, cls=EnhancedJSONEncoder, indent=indent)