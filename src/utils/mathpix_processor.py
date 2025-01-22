import requests
import time
import os
from dataclasses import dataclass
from typing import Optional, Dict, Any
import logging
import json
from pathlib import Path

def setup_logger() -> logging.Logger:
    """Configure and return a logger with both console and file handlers"""
    # Create logger
    logger = logging.getLogger('mathpix_converter')
    logger.setLevel(logging.INFO)
    
    # Remove any existing handlers
    logger.handlers = []
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # Create file handler
    file_handler = logging.FileHandler('mathpix_conversion.log')
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger

logger = setup_logger()

@dataclass
class MathpixConfig:
    """Configuration class for Mathpix API credentials and endpoints"""
    app_id: str
    app_key: str
    base_url: str = "https://api.mathpix.com/v3"
    
    @property
    def headers(self) -> Dict[str, str]:
        return {
            "app_id": self.app_id,
            "app_key": self.app_key,
            "Content-Type": "application/json"
        }

class MathpixPDFConverter:
    """Main class for handling PDF to LaTeX conversion using Mathpix API"""
    
    def __init__(self, config: MathpixConfig):
        logger.info("Initializing MathpixPDFConverter")
        self.config = config

    def process_image(self, image_path: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process an image file using Mathpix API for LaTeX conversion
        
        Args:
            image_path: Path to input image file
            options: Conversion options for Mathpix API
            
        Returns:
            API response containing LaTeX conversion
        """
        logger.info(f"Processing image: {image_path}")
        
        if not os.path.exists(image_path):
            logger.error(f"Image file not found: {image_path}")
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        # Default conversion options for images
        conversion_options = {
            "math_inline_delimiters": ["$", "$"],
            "math_display_delimiters": ["$$", "$$"],
            "formats": ["text", "latex"]
        }
        
        # Update with user-provided options if any
        if options:
            logger.debug(f"Using custom conversion options: {options}")
            conversion_options.update(options)
        
        try:
            with open(image_path, 'rb') as image_file:
                # Remove Content-Type from headers for multipart upload
                headers = self.config.headers.copy()
                headers.pop('Content-Type', None)
                
                files = {
                    'file': ('image.jpg', image_file, 'image/jpeg'),
                }
                
                logger.info("Sending image to Mathpix API")
                response = requests.post(
                    f"{self.config.base_url}/text",
                    headers=headers,
                    files=files,
                    data={
                        "options_json": json.dumps(conversion_options)
                    }
                )
                
                response.raise_for_status()
                result = response.json()
                
                # Save the LaTeX output to a file
                output_path = Path(image_path).parent / f"{Path(image_path).stem}_latex.txt"
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(result.get('text', ''))
                
                logger.info(f"Image processing successful. Output saved to: {output_path}")
                return result
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Image processing failed: {str(e)}")
            if hasattr(e.response, 'text'):
                logger.error(f"Error response: {e.response.text}")
            raise

    def upload_pdf(self, pdf_path: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Upload PDF file to Mathpix for conversion using chunked upload
        """
        logger.info(f"Attempting to upload PDF: {pdf_path}")
        
        if not os.path.exists(pdf_path):
            logger.error(f"PDF file not found: {pdf_path}")
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Default conversion options
        conversion_options = {
            "conversion_formats": {"tex.zip": True},
            "math_inline_delimiters": ["$", "$"],
            "math_display_delimiters": ["$$", "$$"]
        }
        
        # Update with user-provided options if any
        if options:
            logger.debug(f"Using custom conversion options: {options}")
            conversion_options.update(options)
        
        try:
            # Create the multipart form data
            with open(pdf_path, 'rb') as pdf_file:
                # Remove Content-Type from headers for multipart upload
                headers = self.config.headers.copy()
                headers.pop('Content-Type', None)
                
                files = {
                    'file': ('document.pdf', pdf_file, 'application/pdf'),
                }
                
                logger.info("Sending PDF to Mathpix API using chunked upload")
                response = requests.post(
                    f"{self.config.base_url}/pdf",
                    headers=headers,
                    files=files,
                    data={
                        "options_json": json.dumps(conversion_options)
                    },
                    stream=True
                )
                
                response.raise_for_status()
                result = response.json()
                logger.info(f"Upload successful. PDF ID: {result.get('pdf_id', 'unknown')}")
                return result
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Upload failed: {str(e)}")
            # Log more details about the error
            if hasattr(e.response, 'text'):
                logger.error(f"Error response: {e.response.text}")
            raise
        
    def check_status(self, pdf_id: str) -> Dict[str, Any]:
        """
        Check conversion status for a given PDF ID
        
        Args:
            pdf_id: PDF ID returned from upload_pdf
            
        Returns:
            Status response from API
        """
        logger.debug(f"Checking status for PDF ID: {pdf_id}")
        try:
            response = requests.get(
                f"{self.config.base_url}/pdf/{pdf_id}",
                headers=self.config.headers
            )
            response.raise_for_status()
            status = response.json()
            logger.debug(f"Status response: {status}")
            return status
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Status check failed: {str(e)}")
            raise
    
    def download_result(self, pdf_id: str, output_dir: str) -> str:
        """
        Download the converted LaTeX ZIP file
        
        Args:
            pdf_id: PDF ID of the converted document
            output_dir: Directory to save the ZIP file
            
        Returns:
            Path to the downloaded ZIP file
        """
        logger.info(f"Downloading result for PDF ID: {pdf_id}")
        try:
            response = requests.get(
                f"{self.config.base_url}/pdf/{pdf_id}.tex",
                headers=self.config.headers
            )
            response.raise_for_status()
            
            output_path = Path(output_dir) / f"{pdf_id}_latex.zip"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"Result downloaded successfully to: {output_path}")
            return str(output_path)
            
        except (requests.exceptions.RequestException, IOError) as e:
            logger.error(f"Download failed: {str(e)}")
            raise
    
    def convert_pdf(self, pdf_path: str, output_dir: str, 
                   options: Optional[Dict[str, Any]] = None,
                   polling_interval: int = 5,
                   timeout: int = 300) -> str:
        """
        Complete PDF to LaTeX conversion workflow
        
        Args:
            pdf_path: Path to input PDF file
            output_dir: Directory to save the output
            options: Conversion options for Mathpix API
            polling_interval: Time between status checks in seconds
            timeout: Maximum time to wait for conversion in seconds
            
        Returns:
            Path to the downloaded ZIP file
        """
        logger.info(f"Starting conversion workflow for: {pdf_path}")
        logger.info(f"Conversion parameters: polling_interval={polling_interval}s, timeout={timeout}s")
        
        try:
            # Upload PDF
            upload_response = self.upload_pdf(pdf_path, options)
            pdf_id = upload_response["pdf_id"]
            
            # Poll for completion
            start_time = time.time()
            while True:
                if time.time() - start_time > timeout:
                    logger.error("Conversion timed out")
                    raise TimeoutError("Conversion timed out")
                    
                status = self.check_status(pdf_id)
                status_code = status.get("status", "")
                
                if status_code == "completed":
                    logger.info("Conversion completed successfully")
                    break
                elif status_code == "error":
                    error_msg = status.get('error', 'Unknown error')
                    logger.error(f"Conversion failed: {error_msg}")
                    raise Exception(f"Conversion failed: {error_msg}")
                    
                logger.info(f"Conversion in progress... Status: {status_code}")
                time.sleep(polling_interval)
            
            # Download result
            output_path = self.download_result(pdf_id, output_dir)
            logger.info("Conversion workflow completed successfully")
            return output_path
            
        except Exception as e:
            logger.error(f"Conversion workflow failed: {str(e)}")
            raise

def main():
    """Example usage of the MathpixPDFConverter with file type selection"""
    try:
        # Initialize configuration
        config = MathpixConfig(
            app_id="hi_nerdsnextdoor_co_za_4923c0_1dd670",
            app_key="a3702ebb32214ee841af4a675e4e9d663aef498bbf2b6e31802ac9dad07952c6"
        )
        
        # Create converter instance
        converter = MathpixPDFConverter(config)
        
        # Get file type choice from user
        file_type = input("Enter file type to process (pdf/image): ").lower()
        file_path = input("Enter the file path: ")
        
        if file_type == "pdf":
            # Convert PDF with increased timeout
            result_path = converter.convert_pdf(
                pdf_path=file_path,
                output_dir="/home/tmasvita/developer/titan/data/output",
                timeout=600  # Increased timeout for larger files
            )
            logger.info(f"PDF conversion completed. Result saved to: {result_path}")
        
        elif file_type == "image":
            # Process image
            result = converter.process_image(image_path=file_path)
            logger.info(f"Image processing completed:\n{result}")
        
        else:
            logger.error("Invalid file type. Please choose 'pdf' or 'image'")
            raise ValueError("Invalid file type")
            
    except Exception as e:
        logger.error(f"Main workflow failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()