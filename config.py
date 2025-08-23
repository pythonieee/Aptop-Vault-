"""
Configuration settings for the Warranty Vault application
"""

import os
from datetime import timedelta

class Config:
    # Flask configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'warranty-vault-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Aptos blockchain configuration
    APTOS_NODE_URL = os.getenv('APTOS_NODE_URL', 'https://fullnode.devnet.aptoslabs.com/v1')
    APTOS_FAUCET_URL = os.getenv('APTOS_FAUCET_URL', 'https://faucet.devnet.aptoslabs.com')
    
    # Contract configuration
    CONTRACT_ADDRESS = os.getenv('CONTRACT_ADDRESS', '')
    CONTRACT_MODULE_NAME = 'warranty_vault'
    
    # Private key for contract deployment and transactions
    PRIVATE_KEY = os.getenv('APTOS_PRIVATE_KEY', '')
    
    # Cache configuration
    CACHE_FILE = 'data/cache.json'
    CACHE_EXPIRY_HOURS = int(os.getenv('CACHE_EXPIRY_HOURS', '24'))
    
    # Authentication configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-change-in-production')
    JWT_EXPIRATION_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', '1'))
    
    # Rate limiting
    MAX_REQUESTS_PER_MINUTE = int(os.getenv('MAX_REQUESTS_PER_MINUTE', '60'))
    
    # Warranty validation rules
    MAX_WARRANTY_DURATION_YEARS = int(os.getenv('MAX_WARRANTY_DURATION_YEARS', '10'))
    MAX_DESCRIPTION_LENGTH = int(os.getenv('MAX_DESCRIPTION_LENGTH', '1000'))
    MAX_METADATA_SIZE = int(os.getenv('MAX_METADATA_SIZE', '5000'))
    
    # Blockchain transaction settings
    GAS_UNIT_PRICE = int(os.getenv('GAS_UNIT_PRICE', '100'))
    MAX_GAS_AMOUNT = int(os.getenv('MAX_GAS_AMOUNT', '10000'))
    TRANSACTION_TIMEOUT_SECONDS = int(os.getenv('TRANSACTION_TIMEOUT_SECONDS', '30'))
    
    @staticmethod
    def validate_config():
        """Validate that required configuration is present"""
        required_vars = []
        
        if not Config.CONTRACT_ADDRESS:
            required_vars.append('CONTRACT_ADDRESS')
        
        if not Config.PRIVATE_KEY:
            required_vars.append('APTOS_PRIVATE_KEY')
        
        if required_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(required_vars)}")
        
        return True
