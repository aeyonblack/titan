from pathlib import Path
from dataclasses import dataclass
from typing import Tuple

@dataclass
class TexContent:
    question: str
    marking_guide: str

class TexFileReader:
    """A class to handle reading TeX files for questions and marking guides."""
    
    def __init__(self, question_path: str | Path, marking_guide_path: str | Path):
        """
        Initialize the TeX file reader with paths to question and marking guide files.
        
        Args:
            question_path: Path to the question paper TeX file
            marking_guide_path: Path to the marking guide TeX file
        """
        self.question_path = Path(question_path)
        self.marking_guide_path = Path(marking_guide_path)
    
    def _read_file(self, path: Path) -> str:
        """
        Read content from a single file.
        
        Args:
            path: Path to the file to read
            
        Returns:
            str: Content of the file
            
        Raises:
            FileNotFoundError: If the file cannot be found
            IOError: If there are issues reading the file
        """
        try:
            return path.read_text(encoding='utf-8')
        except FileNotFoundError:
            raise FileNotFoundError(f"Could not find file: {path}")
        except IOError as e:
            raise IOError(f"Error reading file {path}: {str(e)}")
    
    def validate_files_exist(self) -> bool:
        """
        Check if both required files exist.
        
        Returns:
            bool: True if both files exist, False otherwise
        """
        return self.question_path.exists() and self.marking_guide_path.exists()
    
    def read_files(self) -> TexContent:
        """
        Read both question paper and marking guide TeX files.
        
        Returns:
            TexContent: A dataclass containing both the question and marking guide content
            
        Raises:
            FileNotFoundError: If either file cannot be found
            IOError: If there are issues reading the files
        """
        question_content = self._read_file(self.question_path)
        marking_guide_content = self._read_file(self.marking_guide_path)
        return TexContent(question_content, marking_guide_content)
    
    def read_files_tuple(self) -> Tuple[str, str]:
        """
        Read both files and return contents as a tuple (maintaining original function's return type).
        
        Returns:
            tuple: (question_content, marking_guide_content)
            
        Raises:
            FileNotFoundError: If either file cannot be found
            IOError: If there are issues reading the files
        """
        content = self.read_files()
        return content.question, content.marking_guide