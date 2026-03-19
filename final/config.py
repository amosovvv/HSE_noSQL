USE_SHARDING = True
_SHARDS_CONFIG = [
    {'host': 'localhost', 'port': 27017},
    {'host': 'localhost', 'port': 27018},
    {'host': 'localhost', 'port': 27019},
]
if USE_SHARDING:
    SHARDS = _SHARDS_CONFIG
else:
    SHARDS = [_SHARDS_CONFIG[0]]
DB_NAME = 'university'
MASTER_SHARD = 0