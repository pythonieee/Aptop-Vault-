"""
Cache management for warranty data and API responses
"""

import json
import os
import time
from datetime import datetime, timedelta
from typing import Any, Optional, Dict
from config import Config
from utils import logger

class CacheManager:
    def __init__(self):
        self.cache_file = Config.CACHE_FILE
        self.expiry_hours = Config.CACHE_EXPIRY_HOURS
        self._ensure_cache_directory()
        self._cache_data = self._load_cache()
    
    def _ensure_cache_directory(self):
        """Ensure cache directory exists"""
        try:
            cache_dir = os.path.dirname(self.cache_file)
            if cache_dir and not os.path.exists(cache_dir):
                os.makedirs(cache_dir, exist_ok=True)
        except Exception as e:
            logger.error(f"Failed to create cache directory: {str(e)}")
    
    def _load_cache(self) -> Dict[str, Any]:
        """Load cache from file"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    cache_data = json.load(f)
                
                # Clean expired entries during load
                self._clean_expired_entries(cache_data)
                return cache_data
            else:
                return {}
        except Exception as e:
            logger.error(f"Failed to load cache: {str(e)}")
            return {}
    
    def _save_cache(self):
        """Save cache to file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self._cache_data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save cache: {str(e)}")
    
    def _clean_expired_entries(self, cache_data: Dict[str, Any]):
        """Remove expired entries from cache"""
        current_time = time.time()
        expired_keys = []
        
        for key, entry in cache_data.items():
            if isinstance(entry, dict) and 'expires_at' in entry:
                if current_time > entry['expires_at']:
                    expired_keys.append(key)
        
        for key in expired_keys:
            del cache_data[key]
        
        if expired_keys:
            logger.info(f"Cleaned {len(expired_keys)} expired cache entries")
    
    def set(self, key: str, value: Any, expiry_hours: Optional[int] = None) -> bool:
        """Set cache entry with expiration"""
        try:
            expiry = expiry_hours or self.expiry_hours
            expires_at = time.time() + (expiry * 3600)  # Convert hours to seconds
            
            self._cache_data[key] = {
                'value': value,
                'created_at': time.time(),
                'expires_at': expires_at
            }
            
            self._save_cache()
            logger.debug(f"Cache set: {key} (expires in {expiry} hours)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set cache entry {key}: {str(e)}")
            return False
    
    def get(self, key: str) -> Optional[Any]:
        """Get cache entry if not expired"""
        try:
            if key not in self._cache_data:
                return None
            
            entry = self._cache_data[key]
            current_time = time.time()
            
            # Check if entry is expired
            if current_time > entry.get('expires_at', 0):
                del self._cache_data[key]
                self._save_cache()
                logger.debug(f"Cache entry expired and removed: {key}")
                return None
            
            logger.debug(f"Cache hit: {key}")
            return entry['value']
            
        except Exception as e:
            logger.error(f"Failed to get cache entry {key}: {str(e)}")
            return None
    
    def delete(self, key: str) -> bool:
        """Delete cache entry"""
        try:
            if key in self._cache_data:
                del self._cache_data[key]
                self._save_cache()
                logger.debug(f"Cache entry deleted: {key}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Failed to delete cache entry {key}: {str(e)}")
            return False
    
    def clear(self) -> bool:
        """Clear all cache entries"""
        try:
            self._cache_data = {}
            self._save_cache()
            logger.info("Cache cleared")
            return True
            
        except Exception as e:
            logger.error(f"Failed to clear cache: {str(e)}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            current_time = time.time()
            total_entries = len(self._cache_data)
            expired_entries = 0
            cache_size = 0
            
            for key, entry in self._cache_data.items():
                if current_time > entry.get('expires_at', 0):
                    expired_entries += 1
                
                # Estimate size
                try:
                    cache_size += len(json.dumps(entry))
                except:
                    pass
            
            return {
                'total_entries': total_entries,
                'expired_entries': expired_entries,
                'active_entries': total_entries - expired_entries,
                'estimated_size_bytes': cache_size,
                'cache_file': self.cache_file,
                'last_updated': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get cache stats: {str(e)}")
            return {'error': str(e)}
    
    def cleanup_expired(self) -> int:
        """Manually cleanup expired entries and return count"""
        try:
            before_count = len(self._cache_data)
            self._clean_expired_entries(self._cache_data)
            after_count = len(self._cache_data)
            
            cleaned_count = before_count - after_count
            
            if cleaned_count > 0:
                self._save_cache()
                logger.info(f"Cleaned up {cleaned_count} expired cache entries")
            
            return cleaned_count
            
        except Exception as e:
            logger.error(f"Failed to cleanup expired entries: {str(e)}")
            return 0
    
    def get_cache_keys(self, pattern: Optional[str] = None) -> list:
        """Get list of cache keys, optionally filtered by pattern"""
        try:
            keys = list(self._cache_data.keys())
            
            if pattern:
                keys = [k for k in keys if pattern in k]
            
            return keys
            
        except Exception as e:
            logger.error(f"Failed to get cache keys: {str(e)}")
            return []
    
    def invalidate_pattern(self, pattern: str) -> int:
        """Invalidate all cache entries matching pattern"""
        try:
            matching_keys = [k for k in self._cache_data.keys() if pattern in k]
            
            for key in matching_keys:
                del self._cache_data[key]
            
            if matching_keys:
                self._save_cache()
                logger.info(f"Invalidated {len(matching_keys)} cache entries matching pattern: {pattern}")
            
            return len(matching_keys)
            
        except Exception as e:
            logger.error(f"Failed to invalidate pattern {pattern}: {str(e)}")
            return 0
    
    def set_with_tags(self, key: str, value: Any, tags: list, expiry_hours: Optional[int] = None) -> bool:
        """Set cache entry with tags for better organization"""
        try:
            expiry = expiry_hours or self.expiry_hours
            expires_at = time.time() + (expiry * 3600)
            
            self._cache_data[key] = {
                'value': value,
                'created_at': time.time(),
                'expires_at': expires_at,
                'tags': tags or []
            }
            
            self._save_cache()
            logger.debug(f"Cache set with tags: {key} {tags}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set cache entry with tags {key}: {str(e)}")
            return False
    
    def invalidate_by_tag(self, tag: str) -> int:
        """Invalidate all cache entries with specific tag"""
        try:
            matching_keys = []
            
            for key, entry in self._cache_data.items():
                if isinstance(entry, dict) and tag in entry.get('tags', []):
                    matching_keys.append(key)
            
            for key in matching_keys:
                del self._cache_data[key]
            
            if matching_keys:
                self._save_cache()
                logger.info(f"Invalidated {len(matching_keys)} cache entries with tag: {tag}")
            
            return len(matching_keys)
            
        except Exception as e:
            logger.error(f"Failed to invalidate by tag {tag}: {str(e)}")
            return 0
