# Инициализация конфигурационного сервера
docker exec configsvr mongosh --eval "rs.initiate({_id: 'configReplSet', members: [{_id: 0, host: 'configsvr:27017'}]})"

# Инициализация шардов
docker exec shard1 mongosh --eval "rs.initiate({_id: 'shard1', members: [{_id: 0, host: 'shard1:27017'}]})"
docker exec shard2 mongosh --eval "rs.initiate({_id: 'shard2', members: [{_id: 0, host: 'shard2:27017'}]})"
docker exec shard3 mongosh --eval "rs.initiate({_id: 'shard3', members: [{_id: 0, host: 'shard3:27017'}]})"

# Добавление шардов в кластер через mongos
docker exec mongos mongosh --eval "
sh.addShard('shard1/shard1:27017');
sh.addShard('shard2/shard2:27017');
sh.addShard('shard3/shard3:27017');
"

# Включение шардинга для базы данных и коллекции
docker exec mongos mongosh --eval "
sh.enableSharding('university');
db.adminCommand({shardCollection: 'university.students', key: {_id: 'hashed'}});
"