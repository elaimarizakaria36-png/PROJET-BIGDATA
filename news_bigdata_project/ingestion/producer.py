from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda x: json.dumps(x).encode('utf-8')
)

article = {
    "title": "AI News",
    "source": "CNN",
    "date": "2026-05-12",
    "content": "Latest AI industry updates"
}

producer.send("news_topic", article)
producer.flush()
print("Article envoyé")
