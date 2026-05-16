from kafka import KafkaConsumer
import json

consumer = KafkaConsumer(
    'news_topic',
    bootstrap_servers='localhost:9092',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

print("Listening for news_topic messages...")
for message in consumer:
    print(message.value)
