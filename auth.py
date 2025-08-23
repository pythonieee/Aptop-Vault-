"""
Authentication and authorization utilities
"""

import jwt
import functools
from datetime import datetime, timedelta
from flask import request, jsonify, current_app
from config import Config
from utils import format_response

def generate_token(account_address):
    """Generate JWT token for account"""
    payload = {
        'account_address': account_address,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
    }
    
    token = jwt.encode(
        payload,
        Config.JWT_SECRET_KEY,
        algorithm='HS256'
    )
    
    return token

def verify_token(token):
    """Verify JWT token and extract account address"""
    try:
        payload = jwt.decode(
            token,
            Config.JWT_SECRET_KEY,
            algorithms=['HS256']
        )
        return {
            'valid': True,
            'account_address': payload['account_address']
        }
    except jwt.ExpiredSignatureError:
        return {
            'valid': False,
            'error': 'Token has expired'
        }
    except jwt.InvalidTokenError:
        return {
            'valid': False,
            'error': 'Invalid token'
        }

def auth_required(f):
    """Decorator to require authentication for API endpoints"""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return format_response(
                success=False,
                error="Authorization header is required"
            ), 401
        
        # Extract token from "Bearer <token>" format
        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return format_response(
                success=False,
                error="Invalid authorization header format. Use 'Bearer <token>'"
            ), 401
        
        # Verify token
        verification_result = verify_token(token)
        
        if not verification_result['valid']:
            return format_response(
                success=False,
                error="Authentication failed",
                details=verification_result['error']
            ), 401
        
        # Check if the token's account address matches the route parameter
        route_account_address = kwargs.get('account_address')
        token_account_address = verification_result['account_address']
        
        if route_account_address and route_account_address != token_account_address:
            return format_response(
                success=False,
                error="Account address mismatch"
            ), 403
        
        # Add account address to kwargs for use in the endpoint
        kwargs['authenticated_address'] = token_account_address
        
        return f(*args, **kwargs)
    
    return decorated_function

def validate_account_address(address):
    """Validate Aptos account address format"""
    if not address:
        return False
    
    # Remove 0x prefix if present
    if address.startswith('0x'):
        address = address[2:]
    
    # Check if it's a valid hex string of correct length
    if len(address) != 64:
        return False
    
    try:
        int(address, 16)
        return True
    except ValueError:
        return False

def get_current_user():
    """Get current authenticated user from request context"""
    auth_header = request.headers.get('Authorization')
    
    if not auth_header:
        return None
    
    try:
        token = auth_header.split(' ')[1]
        verification_result = verify_token(token)
        
        if verification_result['valid']:
            return verification_result['account_address']
    except (IndexError, KeyError):
        pass
    
    return None
