import os
import json
import logging
import time
import requests
from argparse import ArgumentParser
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

# Configure logging with more detailed debug output
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

class QuestionAPIClient:
    """Handles authenticated requests to the question API with retries."""
    
    def __init__(
        self,
        base_url: str,
        auth_token: str,
        timeout: int = 30,  # Increased timeout
        max_retries: int = 3,
        retry_delay: int = 2,
        debug: bool = False
    ):
        self.base_url = base_url.rstrip('/')
        self.auth_token = auth_token
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.debug = debug
        
        # Set debug mode for requests if enabled
        if debug:
            import http.client as http_client
            http_client.HTTPConnection.debuglevel = 1
            requests_logger = logging.getLogger("requests.packages.urllib3")
            requests_logger.setLevel(logging.DEBUG)
            requests_logger.propagate = True
            
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.auth_token}" if auth_token else ""
        })

    def _send_request(
        self,
        endpoint: str,
        data: Dict,
        request_type: str = "POST"
    ) -> Optional[Dict]:
        """Generic request handler with retry logic and improved error handling."""
        url = f"{self.base_url}{endpoint}"
        
        if self.debug:
            logger.debug(f"Sending {request_type} request to {url}")
            logger.debug(f"Request payload: {json.dumps(data, indent=2)}")
            
        for attempt in range(self.max_retries):
            try:
                response = self.session.request(
                    method=request_type,
                    url=url,
                    json=data,
                    timeout=self.timeout
                )
                
                if self.debug:
                    logger.debug(f"Response status: {response.status_code}")
                    logger.debug(f"Response headers: {dict(response.headers)}")
                    logger.debug(f"Response content: {response.text[:1000]}")  # First 1000 chars
                    
                response.raise_for_status()
                return response.json()
                
            except requests.exceptions.RequestException as e:
                logger.error(
                    f"Attempt {attempt + 1}/{self.max_retries} failed for {url}: {str(e)}"
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))  # Exponential backoff
                    
        return None

    def upload_single_question(self, question_data: Dict) -> Optional[Dict]:
        """Upload a single question with improved error handling."""
        return self._send_request("/api/quiz/question", question_data)

    def bulk_upload_single_questions(self, questions: List[Dict]) -> Optional[Dict]:
        """Bulk upload questions with chunking for large datasets."""
        CHUNK_SIZE = 50  # Adjust based on API limits
        results = []
        
        for i in range(0, len(questions), CHUNK_SIZE):
            chunk = questions[i:i + CHUNK_SIZE]
            result = self._send_request("/api/quiz/bulk", {"questions": chunk})
            if result:
                results.append(result)
            logger.info(f"Processed chunk {i//CHUNK_SIZE + 1} of {(len(questions)-1)//CHUNK_SIZE + 1}")
            
        return results

class QuestionUploader:
    """Handles processing of question files/folders with parallel processing."""
    
    def __init__(self, client: QuestionAPIClient, max_workers: int = 4):
        self.client = client
        self.max_workers = max_workers

    def _process_file(self, file_path: Path) -> bool:
        """Process a single file with improved error handling."""
        try:
            with file_path.open('r', encoding='utf-8') as f:
                data = json.load(f)
                result = self.client.upload_single_question(data)
                if result:
                    logger.info(f"Successfully processed {file_path.name}")
                    return True
                return False
        except Exception as e:
            logger.error(f"Error processing {file_path}: {str(e)}")
            return False

    def process_folder(self, folder_path: str, is_bulk: bool = False):
        """Process folder with parallel execution."""
        folder = Path(folder_path)
        if not folder.exists():
            logger.error(f"Folder not found: {folder_path}")
            return

        files = list(folder.glob("*.json"))
        successful = 0
        failed = 0

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_file = {executor.submit(self._process_file, f): f for f in files}
            for future in as_completed(future_to_file):
                file = future_to_file[future]
                try:
                    if future.result():
                        successful += 1
                    else:
                        failed += 1
                except Exception as e:
                    logger.error(f"Error processing {file}: {str(e)}")
                    failed += 1

        logger.info(f"Processing complete. Successful: {successful}, Failed: {failed}")

    def process_bulk_file(self, file_path: str):
        """Process bulk file with improved error handling."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if "questions" not in data:
                    logger.error("Invalid bulk format: missing 'questions' key")
                    return
                    
                results = self.client.bulk_upload_single_questions(data["questions"])
                logger.info(f"Bulk upload completed. Results: {len(results) if results else 0} chunks processed")
                
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON in file: {file_path}")
        except Exception as e:
            logger.error(f"Error processing bulk file: {str(e)}")

def main():
    parser = ArgumentParser(description="Upload questions to eLearning API")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    parser.add_argument("--workers", type=int, default=4, help="Number of worker threads")
    parser.add_argument("--timeout", type=int, default=30, help="Request timeout in seconds")
    
    subparsers = parser.add_subparsers(dest="command", required=True)

    multi_parser = subparsers.add_parser("multi", help="Upload MultiQuestions from folder")
    multi_parser.add_argument("folder", help="Path to folder containing MultiQuestion JSON files")

    single_parser = subparsers.add_parser("single", help="Upload SingleQuestions from folder")
    single_parser.add_argument("folder", help="Path to folder containing SingleQuestion JSON files")

    bulk_parser = subparsers.add_parser("bulk", help="Bulk upload SingleQuestions from file")
    bulk_parser.add_argument("file", help="Path to bulk SingleQuestion JSON file")

    args = parser.parse_args()

    # Configure logging based on debug flag
    if args.debug:
        logger.setLevel(logging.DEBUG)
        logging.getLogger("urllib3").setLevel(logging.DEBUG)

    client = QuestionAPIClient(
        base_url=os.getenv("API_BASE_URL", "http://localhost:5064"),
        auth_token=os.getenv("API_AUTH_TOKEN", ""),
        timeout=args.timeout,
        debug=args.debug
    )
    
    uploader = QuestionUploader(client, max_workers=args.workers)

    try:
        if args.command in ["multi", "single"]:
            uploader.process_folder(args.folder, is_bulk=args.command == "bulk")
        elif args.command == "bulk":
            uploader.process_bulk_file(args.file)
    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")

if __name__ == "__main__":
    main()