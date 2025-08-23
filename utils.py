"""
Utility functions and helpers
"""

import uuid
import time
import logging
import hashlib
from datetime import datetime
from typing import Dict, Any, List
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def generate_warranty_id() -> str:
    """Generate unique warranty ID"""
    # Use timestamp + random UUID for uniqueness
    timestamp = str(int(time.time()))
    unique_id = str(uuid.uuid4()).replace('-', '')[:8]
    return f"WR{timestamp[-6:]}{unique_id.upper()}"

def format_response(success: bool, data: Any = None, error: str = None, 
                   details: str = None, message: str = None) -> Dict[str, Any]:
    """Format standardized API response"""
    response = {
        'success': success,
        'timestamp': datetime.utcnow().isoformat()
    }
    
    if success:
        if data is not None:
            response['data'] = data
        if message:
            response['message'] = message
    else:
        if error:
            response['error'] = error
        if details:
            response['details'] = details
    
    return response

def validate_warranty_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate warranty data input"""
    from models import WarrantyValidator
    return WarrantyValidator.validate_warranty_data(data)

def calculate_warranty_expiry(purchase_date: int, warranty_period_months: int) -> int:
    """Calculate warranty expiry timestamp"""
    # Convert months to seconds (approximate)
    warranty_duration_seconds = warranty_period_months * 30 * 24 * 3600
    return purchase_date + warranty_duration_seconds

def hash_warranty_data(warranty_data: Dict[str, Any]) -> str:
    """Create hash of warranty data for integrity verification"""
    # Sort keys for consistent hashing
    sorted_data = {}
    for key in sorted(warranty_data.keys()):
        if key not in ['created_at', 'warranty_id']:  # Exclude dynamic fields
            sorted_data[key] = warranty_data[key]
    
    # Convert to string and hash
    data_string = str(sorted_data)
    return hashlib.sha256(data_string.encode()).hexdigest()

def validate_aptos_address(address: str) -> bool:
    """Validate Aptos account address format"""
    if not address or not isinstance(address, str):
        return False
    
    # Remove 0x prefix if present
    clean_address = address
    if address.startswith('0x'):
        clean_address = address[2:]
    
    # Check if it's a valid hex string of correct length (64 characters)
    if len(clean_address) != 64:
        return False
    
    try:
        int(clean_address, 16)
        return True
    except ValueError:
        return False

def format_timestamp(timestamp: int) -> str:
    """Format timestamp to human readable date"""
    try:
        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    except:
        return 'Invalid timestamp'

def parse_warranty_metadata(metadata: str) -> Dict[str, Any]:
    """Parse warranty metadata string to dictionary"""
    try:
        import json
        return json.loads(metadata)
    except:
        return {}

def serialize_warranty_metadata(metadata: Dict[str, Any]) -> str:
    """Serialize warranty metadata dictionary to string"""
    try:
        import json
        return json.dumps(metadata, separators=(',', ':'))
    except:
        return '{}'

def calculate_days_until_expiry(expiry_timestamp: int) -> int:
    """Calculate days until warranty expires"""
    current_timestamp = int(time.time())
    if expiry_timestamp <= current_timestamp:
        return 0
    
    days = (expiry_timestamp - current_timestamp) // (24 * 3600)
    return int(days)

def is_warranty_expired(expiry_timestamp: int) -> bool:
    """Check if warranty is expired"""
    current_timestamp = int(time.time())
    return current_timestamp > expiry_timestamp

def sanitize_string(input_string: str, max_length: int = None) -> str:
    """Sanitize string input"""
    if not input_string:
        return ''
    
    # Strip whitespace
    cleaned = str(input_string).strip()
    
    # Truncate if needed
    if max_length and len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    
    return cleaned

def validate_purchase_price(price: Any) -> bool:
    """Validate purchase price value"""
    try:
        price_float = float(price)
        return price_float >= 0 and price_float <= 1000000  # Reasonable limits
    except (ValueError, TypeError):
        return False

def generate_verification_code() -> str:
    """Generate verification code for warranty"""
    import random
    import string
    
    # Generate 8-character alphanumeric code
    characters = string.ascii_uppercase + string.digits
    return ''.join(random.choice(characters) for _ in range(8))

def format_currency(amount: float, currency: str = 'USD') -> str:
    """Format currency amount"""
    try:
        if currency == 'USD':
            return f"${amount:,.2f}"
        else:
            return f"{amount:,.2f} {currency}"
    except:
        return str(amount)

def validate_warranty_category(category: str) -> bool:
    """Validate warranty category"""
    from models import WarrantyValidator
    return category in WarrantyValidator.VALID_CATEGORIES

def extract_warranty_insights(warranty_data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract insights from warranty data"""
    insights = {
        'is_high_value': warranty_data.get('purchase_price', 0) > 1000,
        'warranty_length': 'short' if warranty_data.get('warranty_period_months', 12) <= 12 else 'extended',
        'time_since_purchase': calculate_days_since_purchase(warranty_data.get('purchase_date', 0)),
        'days_until_expiry': calculate_days_until_expiry(warranty_data.get('expiry_date', 0)),
        'is_expired': is_warranty_expired(warranty_data.get('expiry_date', 0))
    }
    
    return insights

def calculate_days_since_purchase(purchase_timestamp: int) -> int:
    """Calculate days since purchase"""
    current_timestamp = int(time.time())
    if purchase_timestamp > current_timestamp:
        return 0
    
    days = (current_timestamp - purchase_timestamp) // (24 * 3600)
    return int(days)

def create_warranty_summary(warranties: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create summary statistics for warranties"""
    if not warranties:
        return {
            'total_count': 0,
            'active_count': 0,
            'expired_count': 0,
            'total_value': 0,
            'average_value': 0,
            'categories': {}
        }
    
    total_count = len(warranties)
    active_count = 0
    expired_count = 0
    total_value = 0
    categories = {}
    
    for warranty in warranties:
        # Count active/expired
        if is_warranty_expired(warranty.get('expiry_date', 0)):
            expired_count += 1
        else:
            active_count += 1
        
        # Sum values
        price = warranty.get('purchase_price', 0)
        if isinstance(price, (int, float)):
            total_value += price
        
        # Count categories
        category = warranty.get('category', 'Unknown')
        categories[category] = categories.get(category, 0) + 1
    
    average_value = total_value / total_count if total_count > 0 else 0
    
    return {
        'total_count': total_count,
        'active_count': active_count,
        'expired_count': expired_count,
        'total_value': total_value,
        'average_value': average_value,
        'categories': categories
    }

def log_warranty_event(event_type: str, warranty_id: str, account_address: str, details: str = None):
    """Log warranty-related events"""
    log_message = f"Warranty Event: {event_type} | ID: {warranty_id} | Account: {account_address[:8]}..."
    
    if details:
        log_message += f" | Details: {details}"
    
    logger.info(log_message)

def validate_json_size(data: Dict[str, Any], max_size_bytes: int = 5000) -> bool:
    """Validate that JSON data doesn't exceed size limit"""
    try:
        import json
        serialized = json.dumps(data)
        return len(serialized.encode('utf-8')) <= max_size_bytes
    except:
        return False
