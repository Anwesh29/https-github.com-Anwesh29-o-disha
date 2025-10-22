"""Redis client service for caching operations"""
from redis import asyncio as aioredis
import json
import logging
from config import settings
from typing import Optional, Any


logger = logging.getLogger(__name__)


class RedisClient:
    """Redis client for caching CRS and other data"""
    
    def __init__(self):
        """Initialize Redis client"""
        try:
            self.client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
            logger.info("Redis client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Redis client: {e}")
            self.client = None
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from Redis by key
        
        Args:
            key: Redis key
            
        Returns:
            Deserialized value or None if not found
        """
        if not self.client:
            return None
        
        try:
            value = await self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting key {key} from Redis: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """
        Set value in Redis with TTL
        
        Args:
            key: Redis key
            value: Value to store (will be JSON serialized)
            ttl: Time to live in seconds (default 1 hour)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            return False
        
        try:
            json_value = json.dumps(value, default=str)
            await self.client.setex(key, ttl, json_value)
            return True
        except Exception as e:
            logger.error(f"Error setting key {key} in Redis: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete key from Redis
        
        Args:
            key: Redis key
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            return False
        
        try:
            await self.client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting key {key} from Redis: {e}")
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching a pattern
        
        Args:
            pattern: Redis key pattern (e.g., "crs:*")
            
        Returns:
            Number of keys deleted
        """
        if not self.client:
            return 0
        
        try:
            keys = await self.client.keys(pattern)
            if keys:
                pipeline = self.client.pipeline()
                for key in keys:
                    pipeline.delete(key)
                await pipeline.execute()
                return len(keys)
            return 0
        except Exception as e:
            logger.error(f"Error deleting pattern {pattern} from Redis: {e}")
            return 0
    
    async def exists(self, key: str) -> bool:
        """
        Check if key exists in Redis
        
        Args:
            key: Redis key
            
        Returns:
            True if key exists, False otherwise
        """
        if not self.client:
            return False
        
        try:
            result = await self.client.exists(key)
            return result > 0
        except Exception as e:
            logger.error(f"Error checking existence of key {key} in Redis: {e}")
            return False
    
    async def get_cache_stats(self) -> dict:
        """
        Get cache statistics for monitoring
        
        Returns:
            Dictionary with cache health metrics (total keys, memory usage, hit rate, etc.)
        """
        if not self.client:
            return {"error": "Redis client not available"}
        
        try:
            info = await self.client.info()
            stats = await self.client.info('stats')
            
            return {
                "total_keys": await self.client.dbsize(),
                "memory_used_mb": info.get('used_memory', 0) / (1024 * 1024),
                "memory_peak_mb": info.get('used_memory_peak', 0) / (1024 * 1024),
                "keyspace_hits": stats.get('keyspace_hits', 0),
                "keyspace_misses": stats.get('keyspace_misses', 0),
                "hit_rate_percentage": self._calculate_hit_rate(
                    stats.get('keyspace_hits', 0), 
                    stats.get('keyspace_misses', 0)
                ),
                "evicted_keys": stats.get('evicted_keys', 0),
                "connected_clients": info.get('connected_clients', 0),
            }
        except Exception as e:
            logger.error(f"Error getting cache stats from Redis: {e}")
            return {"error": str(e)}
    
    def _calculate_hit_rate(self, hits: int, misses: int) -> float:
        """Calculate cache hit rate percentage"""
        total = hits + misses
        if total == 0:
            return 0.0
        return round((hits / total) * 100, 2)
    
    async def increment_hit_counter(self, cache_type: str) -> None:
        """
        Increment cache hit counter for monitoring
        
        Args:
            cache_type: Type of cache (crs, recommendations, jobs, etc.)
        """
        if not self.client:
            return
        
        try:
            key = f"cache:hits:{cache_type}"
            await self.client.incr(key)
            # Set expiration to 7 days for hit counters
            await self.client.expire(key, 7 * 24 * 3600)
        except Exception as e:
            logger.error(f"Error incrementing hit counter for {cache_type}: {e}")
    
    async def increment_miss_counter(self, cache_type: str) -> None:
        """
        Increment cache miss counter for monitoring
        
        Args:
            cache_type: Type of cache (crs, recommendations, jobs, etc.)
        """
        if not self.client:
            return
        
        try:
            key = f"cache:misses:{cache_type}"
            await self.client.incr(key)
            # Set expiration to 7 days for miss counters
            await self.client.expire(key, 7 * 24 * 3600)
        except Exception as e:
            logger.error(f"Error incrementing miss counter for {cache_type}: {e}")
    
    async def get_hit_rate(self, cache_type: str) -> float:
        """
        Calculate cache hit rate for a specific cache type
        
        Args:
            cache_type: Type of cache (crs, recommendations, jobs, etc.)
            
        Returns:
            Hit rate percentage (0-100)
        """
        if not self.client:
            return 0.0
        
        try:
            hits = await self.client.get(f"cache:hits:{cache_type}") or 0
            misses = await self.client.get(f"cache:misses:{cache_type}") or 0
            
            hits = int(hits)
            misses = int(misses)
            
            return self._calculate_hit_rate(hits, misses)
        except Exception as e:
            logger.error(f"Error calculating hit rate for {cache_type}: {e}")
            return 0.0

