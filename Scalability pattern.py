"""
Scalability Patterns
Topics:
Sharding strategies
Read replicas and CQRS scaling
Cache-Aside and Write-Through patterns
Rate limiting and throttling
Code Lab: Database Sharding
"""
# sharding/router.py
class ShardingRouter:
    """Database router for horizontal partitioning"""
    
    def __init__(self):
        self.shard_count = 4
        self.shard_map = {
            0: 'shard_0',
            1: 'shard_1', 
            2: 'shard_2',
            3: 'shard_3'
        }
    
    def _get_shard(self, model, **hints):
        """Consistent hashing for shard selection"""
        if hasattr(model, 'user_id'):
            shard_key = hints.get('user_id', model.user_id)
            return self.shard_map[hash(shard_key) % self.shard_count]
        return 'default'
    
    def db_for_read(self, model, **hints):
        # Read from replica if available
        shard = self._get_shard(model, **hints)
        return f"{shard}_replica" if f"{shard}_replica" in connections else shard
    
    def db_for_write(self, model, **hints):
        return self._get_shard(model, **hints)
    
    def allow_relation(self, obj1, obj2, **hints):
        # Only allow relations within same shard
        return self._get_shard(obj1) == self._get_shard(obj2)
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return db.startswith('shard_')

# Cache strategies
class CacheAsideRepository:
    """Cache-Aside pattern implementation"""
    
    def __init__(self, repository, cache, serializer):
        self.repo = repository
        self.cache = cache
        self.serializer = serializer
        self.ttl = 3600
    
    def get(self, id: str) -> Optional[DomainModel]:
        # Try cache
        cached = self.cache.get(f"entity:{id}")
        if cached:
            return self.serializer.deserialize(cached)
        
        # Fallback to DB
        entity = self.repo.get(id)
        if entity:
            self.cache.set(
                f"entity:{id}",
                self.serializer.serialize(entity),
                self.ttl
            )
        return entity
    
    def save(self, entity: DomainModel) -> None:
        self.repo.save(entity)
        # Invalidate cache
        self.cache.delete(f"entity:{entity.id}")
        # Or update cache (write-through)
        # self.cache.set(f"entity:{entity.id}", self.serializer.serialize(entity))