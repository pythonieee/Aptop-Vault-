"""
Data models and validation schemas for warranty management
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import re

class WarrantyModel:
    """Data model for warranty objects"""
    
    def __init__(self, warranty_data: Dict[str, Any]):
        self.warranty_id = warranty_data.get('warranty_id')
        self.account_address = warranty_data.get('account_address')
        self.product_name = warranty_data.get('product_name')
        self.description = warranty_data.get('description', '')
        self.category = warranty_data.get('category', 'General')
        self.purchase_date = warranty_data.get('purchase_date')
        self.expiry_date = warranty_data.get('expiry_date')
        self.purchase_price = warranty_data.get('purchase_price', 0)
        self.retailer = warranty_data.get('retailer', '')
        self.retailer_address = warranty_data.get('retailer_address', '')
        self.serial_number = warranty_data.get('serial_number', '')
        self.model_number = warranty_data.get('model_number', '')
        self.warranty_terms = warranty_data.get('warranty_terms', '')
        self.created_at = warranty_data.get('created_at')
        self.status = warranty_data.get('status', 'active')
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            'warranty_id': self.warranty_id,
            'account_address': self.account_address,
            'product_name': self.product_name,
            'description': self.description,
            'category': self.category,
            'purchase_date': self.purchase_date,
            'expiry_date': self.expiry_date,
            'purchase_price': self.purchase_price,
            'retailer': self.retailer,
            'retailer_address': self.retailer_address,
            'serial_number': self.serial_number,
            'model_number': self.model_number,
            'warranty_terms': self.warranty_terms,
            'created_at': self.created_at,
            'status': self.status
        }
    
    def is_expired(self) -> bool:
        """Check if warranty is expired"""
        current_timestamp = int(datetime.utcnow().timestamp())
        return current_timestamp > self.expiry_date
    
    def days_until_expiry(self) -> int:
        """Get days until warranty expires"""
        current_timestamp = int(datetime.utcnow().timestamp())
        if self.expiry_date <= current_timestamp:
            return 0
        
        days = (self.expiry_date - current_timestamp) // (24 * 3600)
        return int(days)

class WarrantyValidationError(Exception):
    """Custom exception for warranty validation errors"""
    pass

class WarrantyValidator:
    """Validator for warranty data"""
    
    REQUIRED_FIELDS = [
        'product_name'
    ]
    
    OPTIONAL_FIELDS = [
        'description',
        'category',
        'purchase_date',
        'warranty_period_months',
        'purchase_price',
        'retailer',
        'retailer_address',
        'serial_number',
        'model_number',
        'warranty_terms'
    ]
    
    VALID_CATEGORIES = [
        'Electronics',
        'Appliances',
        'Automotive',
        'Clothing',
        'Furniture',
        'Jewelry',
        'Sports',
        'Tools',
        'General'
    ]
    
    @staticmethod
    def validate_warranty_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate warranty data and return validation result"""
        errors = []
        warnings = []
        
        # Check required fields
        for field in WarrantyValidator.REQUIRED_FIELDS:
            if field not in data or not data[field]:
                errors.append(f"Missing required field: {field}")
        
        # Validate product name
        if 'product_name' in data:
            product_name = data['product_name']
            if not isinstance(product_name, str):
                errors.append("Product name must be a string")
            elif len(product_name.strip()) < 2:
                errors.append("Product name must be at least 2 characters long")
            elif len(product_name) > 200:
                errors.append("Product name must be less than 200 characters")
        
        # Validate description
        if 'description' in data and data['description']:
            description = data['description']
            if not isinstance(description, str):
                errors.append("Description must be a string")
            elif len(description) > 1000:
                errors.append("Description must be less than 1000 characters")
        
        # Validate category
        if 'category' in data and data['category']:
            category = data['category']
            if category not in WarrantyValidator.VALID_CATEGORIES:
                warnings.append(f"Category '{category}' is not in recommended categories")
        
        # Validate purchase date
        if 'purchase_date' in data and data['purchase_date']:
            purchase_date = data['purchase_date']
            if not isinstance(purchase_date, (int, float)):
                errors.append("Purchase date must be a timestamp")
            else:
                current_timestamp = int(datetime.utcnow().timestamp())
                # Check if purchase date is not too far in the future
                if purchase_date > current_timestamp + (7 * 24 * 3600):  # 7 days in future
                    errors.append("Purchase date cannot be more than 7 days in the future")
                
                # Check if purchase date is not too far in the past (10 years)
                if purchase_date < current_timestamp - (10 * 365 * 24 * 3600):
                    warnings.append("Purchase date is more than 10 years ago")
        
        # Validate warranty period
        if 'warranty_period_months' in data and data['warranty_period_months']:
            warranty_period = data['warranty_period_months']
            if not isinstance(warranty_period, (int, float)):
                errors.append("Warranty period must be a number")
            elif warranty_period <= 0:
                errors.append("Warranty period must be positive")
            elif warranty_period > 120:  # 10 years
                errors.append("Warranty period cannot exceed 120 months")
        
        # Validate purchase price
        if 'purchase_price' in data and data['purchase_price']:
            purchase_price = data['purchase_price']
            if not isinstance(purchase_price, (int, float)):
                errors.append("Purchase price must be a number")
            elif purchase_price < 0:
                errors.append("Purchase price cannot be negative")
            elif purchase_price > 1000000:  # 1 million
                warnings.append("Purchase price seems unusually high")
        
        # Validate retailer
        if 'retailer' in data and data['retailer']:
            retailer = data['retailer']
            if not isinstance(retailer, str):
                errors.append("Retailer must be a string")
            elif len(retailer) > 200:
                errors.append("Retailer name must be less than 200 characters")
        
        # Validate serial number
        if 'serial_number' in data and data['serial_number']:
            serial_number = data['serial_number']
            if not isinstance(serial_number, str):
                errors.append("Serial number must be a string")
            elif len(serial_number) > 100:
                errors.append("Serial number must be less than 100 characters")
        
        # Validate model number
        if 'model_number' in data and data['model_number']:
            model_number = data['model_number']
            if not isinstance(model_number, str):
                errors.append("Model number must be a string")
            elif len(model_number) > 100:
                errors.append("Model number must be less than 100 characters")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    @staticmethod
    def validate_account_address(address: str) -> bool:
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
        
        # Check if all characters are valid hex
        hex_pattern = re.compile(r'^[0-9a-fA-F]+$')
        return bool(hex_pattern.match(clean_address))
    
    @staticmethod
    def sanitize_warranty_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize and clean warranty data"""
        sanitized = {}
        
        # Clean string fields
        string_fields = ['product_name', 'description', 'category', 'retailer', 
                        'retailer_address', 'serial_number', 'model_number', 'warranty_terms']
        
        for field in string_fields:
            if field in data and data[field]:
                # Strip whitespace and normalize
                sanitized[field] = str(data[field]).strip()
        
        # Clean numeric fields
        numeric_fields = ['purchase_date', 'warranty_period_months', 'purchase_price']
        
        for field in numeric_fields:
            if field in data and data[field] is not None:
                try:
                    if field == 'warranty_period_months':
                        sanitized[field] = int(float(data[field]))
                    elif field == 'purchase_date':
                        sanitized[field] = int(float(data[field]))
                    else:
                        sanitized[field] = float(data[field])
                except (ValueError, TypeError):
                    pass  # Skip invalid numeric values
        
        return sanitized

class WarrantySearchFilter:
    """Filter for warranty search operations"""
    
    def __init__(self):
        self.category = None
        self.status = None
        self.expired = None
        self.min_price = None
        self.max_price = None
        self.date_from = None
        self.date_to = None
        self.retailer = None
    
    def apply_filter(self, warranties: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply filter to list of warranties"""
        filtered = warranties
        
        if self.category:
            filtered = [w for w in filtered if w.get('category', '').lower() == self.category.lower()]
        
        if self.status:
            filtered = [w for w in filtered if w.get('status', '').lower() == self.status.lower()]
        
        if self.expired is not None:
            current_timestamp = int(datetime.utcnow().timestamp())
            if self.expired:
                filtered = [w for w in filtered if w.get('expiry_date', 0) <= current_timestamp]
            else:
                filtered = [w for w in filtered if w.get('expiry_date', 0) > current_timestamp]
        
        if self.min_price is not None:
            filtered = [w for w in filtered if w.get('purchase_price', 0) >= self.min_price]
        
        if self.max_price is not None:
            filtered = [w for w in filtered if w.get('purchase_price', 0) <= self.max_price]
        
        if self.date_from:
            filtered = [w for w in filtered if w.get('purchase_date', 0) >= self.date_from]
        
        if self.date_to:
            filtered = [w for w in filtered if w.get('purchase_date', 0) <= self.date_to]
        
        if self.retailer:
            filtered = [w for w in filtered if self.retailer.lower() in w.get('retailer', '').lower()]
        
        return filtered
