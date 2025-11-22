import os
import uuid
from werkzeug.utils import secure_filename
from typing import Tuple
import config

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_reference_image(file) -> Tuple[str, str]:
    """
    Save uploaded reference image.
    
    Args:
        file: File object from Flask request
        
    Returns:
        Tuple of (reference_image_id, reference_image_url)
    """
    if not file or file.filename == '':
        raise ValueError("No file provided")
    
    if not allowed_file(file.filename):
        raise ValueError(f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}")
    
    # Generate unique filename
    file_ext = file.filename.rsplit('.', 1)[1].lower()
    unique_id = str(uuid.uuid4())
    filename = f"{unique_id}.{file_ext}"
    
    # Save file
    filepath = os.path.join(config.UPLOAD_DIR, filename)
    file.save(filepath)
    
    # Generate URL (relative to backend)
    file_url = f"/uploads/{filename}"
    
    return unique_id, file_url


def get_reference_image_path(reference_image_id: str) -> str:
    """
    Get the file path for a reference image by ID.
    
    Args:
        reference_image_id: The unique ID of the reference image
        
    Returns:
        Full file path to the image
    """
    # Find file with this ID
    for filename in os.listdir(config.UPLOAD_DIR):
        if filename.startswith(reference_image_id):
            return os.path.join(config.UPLOAD_DIR, filename)
    
    raise FileNotFoundError(f"Reference image not found: {reference_image_id}")


def get_reference_image_url(reference_image_id: str) -> str:
    """
    Get the URL for a reference image by ID.
    
    Args:
        reference_image_id: The unique ID of the reference image
        
    Returns:
        URL to access the image
    """
    # Find file with this ID
    for filename in os.listdir(config.UPLOAD_DIR):
        if filename.startswith(reference_image_id):
            return f"/uploads/{filename}"
    
    raise FileNotFoundError(f"Reference image not found: {reference_image_id}")
