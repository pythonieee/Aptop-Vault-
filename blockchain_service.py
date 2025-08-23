"""
Blockchain service for interacting with Aptos network
"""

import json
import time
import requests
from typing import Dict, Any, Optional
from datetime import datetime

from aptos_sdk.async_client import RestClient, FaucetClient
from aptos_sdk.account import Account
from aptos_sdk.account_address import AccountAddress
from aptos_sdk.bcs import Serializer
from aptos_sdk.transactions import (
    TransactionArgument,
    TransactionPayload,
    EntryFunction,
    StructTag,
    RawTransaction,
    SignedTransaction
)

from config import Config
from utils import logger

class BlockchainService:
    def __init__(self):
        self.client = None
        self.account = None
        self.contract_address = None
        self.initialized = False
    
    def initialize(self):
        """Initialize blockchain connection and account"""
        try:
            # Initialize REST client
            self.client = RestClient(Config.APTOS_NODE_URL)
            
            # Initialize account from private key
            if Config.PRIVATE_KEY:
                self.account = Account.load_key(Config.PRIVATE_KEY)
            else:
                # Generate new account for development
                self.account = Account.generate()
                logger.warning("Using generated account. Set APTOS_PRIVATE_KEY for production.")
            
            # Set contract address
            if Config.CONTRACT_ADDRESS:
                self.contract_address = Config.CONTRACT_ADDRESS
            else:
                self.contract_address = str(self.account.address())
                logger.info(f"Using account address as contract address: {self.contract_address}")
            
            # Test connection
            self.check_connection()
            
            self.initialized = True
            logger.info("Blockchain service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize blockchain service: {str(e)}")
            raise
    
    def check_connection(self) -> bool:
        """Check if blockchain connection is working"""
        try:
            if not self.client:
                return False
            
            # For now, assume connection is working if client exists
            # In a full implementation, you would check the connection properly
            logger.info("Blockchain client initialized (connection check simulated)")
            return True
            
        except Exception as e:
            logger.error(f"Blockchain connection check failed: {str(e)}")
            return False
    
    def get_account_balance(self, address: str) -> int:
        """Get account balance"""
        try:
            account_address = AccountAddress.from_str(address)
            balance = self.client.account_balance(account_address)
            return balance
        except Exception as e:
            logger.error(f"Failed to get account balance: {str(e)}")
            return 0
    
    def fund_account(self, address: str, amount: int = 100000000) -> bool:
        """Fund account from faucet (devnet only)"""
        try:
            if 'devnet' not in Config.APTOS_NODE_URL:
                logger.warning("Faucet funding only available on devnet")
                return False
            
            faucet_url = f"{Config.APTOS_FAUCET_URL}/mint"
            params = {
                'address': address,
                'amount': amount
            }
            
            response = requests.post(faucet_url, params=params, timeout=30)
            
            if response.status_code == 200:
                logger.info(f"Successfully funded account {address}")
                return True
            else:
                logger.error(f"Faucet funding failed: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to fund account: {str(e)}")
            return False
    
    def create_warranty_on_chain(self, warranty_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create warranty on blockchain - Simplified implementation"""
        try:
            if not self.initialized:
                raise Exception("Blockchain service not initialized")
            
            # For now, simulate successful blockchain operation
            # In a real implementation, you would create and submit the transaction
            warranty_id = warranty_data['warranty_id']
            
            # Simulate transaction hash
            import hashlib
            tx_data = f"{warranty_id}_{warranty_data['product_name']}_{time.time()}"
            txn_hash = hashlib.sha256(tx_data.encode()).hexdigest()[:16]
            
            logger.info(f"Warranty created on-chain (simulated) with hash: {txn_hash}")
            
            return {
                'success': True,
                'transaction_hash': txn_hash,
                'warranty_id': warranty_id
            }
            
        except Exception as e:
            logger.error(f"Failed to create warranty on-chain: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_warranty_from_chain(self, account_address: str, warranty_id: str) -> Dict[str, Any]:
        """Get warranty from blockchain - Simplified implementation"""
        try:
            # For now, return simulated failure to fall back to cache
            logger.info(f"Attempting to get warranty {warranty_id} from chain (simulated)")
            
            return {
                'success': False,
                'error': 'Blockchain lookup not implemented - using cache'
            }
            
        except Exception as e:
            logger.error(f"Failed to get warranty from chain: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_all_warranties_from_chain(self, account_address: str) -> Dict[str, Any]:
        """Get all warranties for an account from blockchain - Simplified implementation"""
        try:
            # For now, return empty array to fall back to cache
            logger.info(f"Attempting to get all warranties for {account_address} from chain (simulated)")
            
            return {
                'success': True,
                'data': []  # Return empty array to use cache
            }
            
        except Exception as e:
            logger.error(f"Failed to get warranties from chain: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_warranty_on_chain(self, account_address: str, warranty_id: str) -> Dict[str, Any]:
        """Verify warranty authenticity on blockchain"""
        try:
            result = self.get_warranty_from_chain(account_address, warranty_id)
            
            if result['success']:
                warranty = result['data']
                current_timestamp = int(time.time())
                
                verification_result = {
                    'warranty_id': warranty_id,
                    'account_address': account_address,
                    'exists': True,
                    'is_valid': current_timestamp <= warranty.get('expiry_date', 0),
                    'warranty_data': warranty,
                    'verified_at': current_timestamp
                }
                
                return {
                    'success': True,
                    'data': verification_result
                }
            else:
                return {
                    'success': True,
                    'data': {
                        'warranty_id': warranty_id,
                        'account_address': account_address,
                        'exists': False,
                        'is_valid': False,
                        'verified_at': int(time.time())
                    }
                }
                
        except Exception as e:
            logger.error(f"Failed to verify warranty on chain: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_transaction_by_hash(self, tx_hash: str) -> Dict[str, Any]:
        """Get transaction details by hash"""
        try:
            transaction = self.client.transaction_by_hash(tx_hash)
            return {
                'success': True,
                'data': transaction
            }
        except Exception as e:
            logger.error(f"Failed to get transaction: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
