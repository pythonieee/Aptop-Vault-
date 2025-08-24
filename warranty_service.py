"""
Warranty service for business logic and data management
"""

import json
import uuid
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List

from blockchain_service import BlockchainService
from cache_manager import CacheManager
from config import Config
from utils import logger, generate_warranty_id

class WarrantyService:
    def __init__(self, blockchain_service: BlockchainService, cache_manager: CacheManager):
        self.blockchain_service = blockchain_service
        self.cache_manager = cache_manager
    
    def create_warranty(self, account_address: str, warranty_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new warranty"""
        try:
            # Use provided warranty ID or generate unique one
            warranty_id = warranty_data.get('warranty_id') or generate_warranty_id()
            
            # Prepare warranty data
            current_timestamp = int(time.time())
            
            # Use provided expiry date or calculate from warranty period
            if 'expiry_date' in warranty_data:
                expiry_date = warranty_data['expiry_date']
            else:
                warranty_period_months = warranty_data.get('warranty_period_months', 12)
                expiry_date = current_timestamp + (warranty_period_months * 30 * 24 * 3600)  # Approximate
            
            formatted_warranty = {
                'warranty_id': warranty_id,
                'account_address': account_address,
                'product_name': warranty_data['product_name'],
                'description': warranty_data.get('description', ''),
                'category': warranty_data.get('category', 'General'),
                'purchase_date': warranty_data.get('purchase_date', current_timestamp),
                'expiry_date': expiry_date,
                'purchase_price': warranty_data.get('purchase_price', 0),
                'retailer': warranty_data.get('retailer', ''),
                'retailer_address': warranty_data.get('retailer_address', ''),
                'serial_number': warranty_data.get('serial_number', ''),
                'model_number': warranty_data.get('model_number', ''),
                'warranty_terms': warranty_data.get('warranty_terms', ''),
                'created_at': current_timestamp,
                'is_active': True,
                'status': 'active'
            }
            
            # Store on blockchain
            blockchain_result = self.blockchain_service.create_warranty_on_chain(formatted_warranty)
            
            if blockchain_result['success']:
                # Cache the warranty
                cache_key = f"warranty_{account_address}_{warranty_id}"
                self.cache_manager.set(cache_key, formatted_warranty)
                
                # Update account warranties cache
                self._update_account_warranties_cache(account_address, formatted_warranty)
                
                logger.info(f"Warranty created successfully: {warranty_id}")
                
                return {
                    'success': True,
                    'data': {
                        'warranty_id': warranty_id,
                        'transaction_hash': blockchain_result['transaction_hash'],
                        'warranty_data': formatted_warranty
                    }
                }
            else:
                return {
                    'success': False,
                    'error': blockchain_result['error']
                }
                
        except Exception as e:
            logger.error(f"Failed to create warranty: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_warranty(self, account_address: str, warranty_id: str) -> Dict[str, Any]:
        """Get a specific warranty"""
        try:
            # Try cache first
            cache_key = f"warranty_{account_address}_{warranty_id}"
            cached_warranty = self.cache_manager.get(cache_key)
            
            if cached_warranty:
                logger.info(f"Warranty retrieved from cache: {warranty_id}")
                return {
                    'success': True,
                    'data': cached_warranty
                }
            
            # Get from blockchain
            blockchain_result = self.blockchain_service.get_warranty_from_chain(
                account_address, warranty_id
            )
            
            if blockchain_result['success']:
                warranty_data = blockchain_result['data']
                
                # Cache the result
                self.cache_manager.set(cache_key, warranty_data)
                
                return {
                    'success': True,
                    'data': warranty_data
                }
            else:
                return {
                    'success': False,
                    'error': blockchain_result['error']
                }
                
        except Exception as e:
            logger.error(f"Failed to get warranty: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_warranties(self, account_address: str) -> Dict[str, Any]:
        """Get all warranties for an account"""
        try:
            # Try cache first
            cache_key = f"warranties_{account_address}"
            cached_warranties = self.cache_manager.get(cache_key)
            
            if cached_warranties:
                logger.info(f"Warranties retrieved from cache for: {account_address}")
                return {
                    'success': True,
                    'data': cached_warranties
                }
            
            # Get from blockchain
            blockchain_result = self.blockchain_service.get_all_warranties_from_chain(account_address)
            
            if blockchain_result['success']:
                warranties = blockchain_result['data']
                
                # Cache the result
                self.cache_manager.set(cache_key, warranties, expiry_hours=1)  # Shorter cache for list
                
                return {
                    'success': True,
                    'data': warranties
                }
            else:
                return {
                    'success': False,
                    'error': blockchain_result['error']
                }
                
        except Exception as e:
            logger.error(f"Failed to get warranties: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_warranty(self, account_address: str, warranty_id: str) -> Dict[str, Any]:
        """Verify warranty authenticity"""
        try:
            # First try to get the warranty from cache or blockchain
            warranty_result = self.get_warranty(account_address, warranty_id)
            
            if warranty_result['success']:
                warranty_data = warranty_result['data']
                current_timestamp = int(time.time())
                
                # Check if warranty is valid (not expired and active)
                is_valid = (
                    warranty_data.get('is_active', True) and 
                    warranty_data.get('expiry_date', 0) > current_timestamp
                )
                
                verification_data = {
                    'warranty_id': warranty_id,
                    'account_address': account_address,
                    'exists': True,
                    'is_valid': is_valid,
                    'warranty': warranty_data,
                    'verified_at': current_timestamp
                }
                
                logger.info(f"Warranty verification: {warranty_id} - Valid: {is_valid}")
                
                return {
                    'success': True,
                    'data': verification_data
                }
            else:
                # Warranty not found
                verification_data = {
                    'warranty_id': warranty_id,
                    'account_address': account_address,
                    'exists': False,
                    'is_valid': False,
                    'warranty': None,
                    'verified_at': int(time.time())
                }
                
                return {
                    'success': True,
                    'data': verification_data
                }
                
        except Exception as e:
            logger.error(f"Failed to verify warranty: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get warranty system statistics"""
        try:
            stats = {
                'total_warranties_created': 0,
                'active_warranties': 0,
                'expired_warranties': 0,
                'total_accounts': 0,
                'verification_requests_today': 0,
                'popular_categories': {},
                'average_warranty_period': 0,
                'last_updated': datetime.utcnow().isoformat()
            }
            
            # Try to get cached stats
            cached_stats = self.cache_manager.get('system_stats')
            if cached_stats:
                return cached_stats
            
            # In a real implementation, these would be calculated from blockchain data
            # For now, return basic stats
            self.cache_manager.set('system_stats', stats, expiry_hours=1)
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get statistics: {str(e)}")
            return {
                'total_warranties_created': 0,
                'error': str(e)
            }
    
    def _update_account_warranties_cache(self, account_address: str, new_warranty: Dict[str, Any]):
        """Update the cached list of warranties for an account"""
        try:
            cache_key = f"warranties_{account_address}"
            cached_warranties = self.cache_manager.get(cache_key)
            
            if cached_warranties is None:
                cached_warranties = []
            
            # Add new warranty to the list
            cached_warranties.append(new_warranty)
            
            # Update cache
            self.cache_manager.set(cache_key, cached_warranties, expiry_hours=1)
            
        except Exception as e:
            logger.error(f"Failed to update warranties cache: {str(e)}")
    
    def search_warranties(self, account_address: str, query: str) -> Dict[str, Any]:
        """Search warranties by product name, category, or retailer"""
        try:
            # Get all warranties for the account
            warranties_result = self.get_warranties(account_address)
            
            if not warranties_result['success']:
                return warranties_result
            
            warranties = warranties_result['data']
            query_lower = query.lower()
            
            # Filter warranties based on search query
            matching_warranties = []
            for warranty in warranties:
                if (query_lower in warranty.get('product_name', '').lower() or
                    query_lower in warranty.get('category', '').lower() or
                    query_lower in warranty.get('retailer', '').lower() or
                    query_lower in warranty.get('description', '').lower()):
                    matching_warranties.append(warranty)
            
            return {
                'success': True,
                'data': matching_warranties
            }
            
        except Exception as e:
            logger.error(f"Failed to search warranties: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def delete_warranty(self, account_address: str, warranty_id: str) -> Dict[str, Any]:
        """Delete a warranty"""
        try:
            # First check if warranty exists
            warranty_result = self.get_warranty(account_address, warranty_id)
            
            if not warranty_result['success']:
                return {
                    'success': False,
                    'error': 'Warranty not found'
                }
            
            # In a real blockchain implementation, you would deactivate the warranty on-chain
            # For now, we'll simulate this by marking it as inactive in cache
            warranty_data = warranty_result['data']
            warranty_data['is_active'] = False
            warranty_data['deleted_at'] = int(time.time())
            warranty_data['status'] = 'deleted'
            
            # Update cache with deactivated warranty
            cache_key = f"warranty_{account_address}_{warranty_id}"
            self.cache_manager.set(cache_key, warranty_data)
            
            # Remove from account warranties cache
            self._remove_from_account_warranties_cache(account_address, warranty_id)
            
            logger.info(f"Warranty deleted successfully: {warranty_id}")
            
            return {
                'success': True,
                'data': {
                    'warranty_id': warranty_id,
                    'deleted_at': warranty_data['deleted_at'],
                    'message': 'Warranty has been deactivated'
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to delete warranty: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def _remove_from_account_warranties_cache(self, account_address: str, warranty_id: str):
        """Remove warranty from the cached list of warranties for an account"""
        try:
            cache_key = f"warranties_{account_address}"
            cached_warranties = self.cache_manager.get(cache_key)
            
            if cached_warranties:
                # Remove the warranty from the list
                updated_warranties = [
                    w for w in cached_warranties 
                    if w.get('warranty_id') != warranty_id
                ]
                
                # Update cache
                self.cache_manager.set(cache_key, updated_warranties, expiry_hours=1)
                
        except Exception as e:
            logger.error(f"Failed to remove warranty from cache: {str(e)}")
