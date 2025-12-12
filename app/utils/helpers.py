"""Helper utilities."""

import re
from bson import ObjectId


def sanitize_organization_name(org_name: str) -> str:
    """
    Sanitize organization name for use as MongoDB collection name.
    
    Replaces spaces and special characters with underscores,
    converts to lowercase, and ensures it starts with a letter.
    
    Args:
        org_name: The organization name to sanitize.
    
    Returns:
        A sanitized string suitable for use as a collection name.
    """
    # Replace spaces and special chars with underscores
    sanitized = re.sub(r"[^\w]", "_", org_name).lower()
    # Remove leading digits if any
    sanitized = re.sub(r"^[0-9_]+", "", sanitized)
    # Ensure not empty
    if not sanitized:
        sanitized = "org"
    return f"org_{sanitized}"


def is_valid_object_id(id_str: str) -> bool:
    """Check if a string is a valid MongoDB ObjectId."""
    try:
        ObjectId(id_str)
        return True
    except Exception:
        return False


def convert_to_object_id(id_str: str) -> ObjectId:
    """Convert a string to ObjectId, raising ValueError if invalid."""
    try:
        return ObjectId(id_str)
    except Exception as e:
        raise ValueError(f"Invalid ObjectId: {id_str}") from e
