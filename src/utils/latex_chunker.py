import re
import os
from pathlib import Path
from typing import Dict, Tuple
from enum import Enum

class DocumentType(Enum):
    QUESTION_PAPER = "questions"
    MARKING_GUIDE = "marking_guide"

class LatexChunker:
    def __init__(self, output_dir: str = "../data/chunk"):
        self.output_dir = Path(output_dir)
        self.question_pattern = re.compile(r'\\section\*\{QUESTION\s+(\d+)\}(.*?)(?=\\section\*\{QUESTION\s+\d+\}|\\end\{document\})', re.DOTALL)

    def determine_document_type(self, content: str) -> DocumentType:
        if "MARKING" in content.upper()[:2000] or "MEMORANDUM" in content.upper()[:2000]:
            return DocumentType.MARKING_GUIDE
        return DocumentType.QUESTION_PAPER
        
    def extract_questions(self, content: str) -> Dict[int, str]:
        questions = {}
        matches = self.question_pattern.finditer(content)

        for match in matches:
            question_num = int(match.group(1))
            question_content = match.group(2).strip()
            questions[question_num] = question_content

        return questions
    
    def write_chunks(self, questions: Dict[int, str], doc_type: DocumentType):
        chunk_dir = self.output_dir / doc_type.value
        chunk_dir.mkdir(parents=True, exist_ok=True)

        for num, content in questions.items():
            output_file = chunk_dir / f"question_{num}.tex"
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(content)
    
    def process_file(self, filepath: str) -> Tuple[int, DocumentType]:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        doc_type = self.determine_document_type(content)

        questions = self.extract_questions(content)
        self.write_chunks(questions, doc_type)

        return len(questions), doc_type
    
def main():
    print('Running main')
    chunker = LatexChunker()

    test_files = [
        "../data/latex/question/2025_01_18_ec019c9316885985d58dg.tex",
        "../data/latex/memo/2025_01_18_816cb713be420512aad0g.tex"
    ]

    for file in  test_files: 
        if os.path.exists(file):
            try:
                num_chunks, doc_type = chunker.process_file(file)
                print(f"Processed {file}: Created {num_chunks} chunks in {doc_type.value}/")
            except Exception as e:
                print(f"Error processing {file}: {str(e)}")
        else:
            print(f"File not found: {file}")

if __name__ == "__main__":
        main()