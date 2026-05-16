#!/usr/bin/env python3
"""
Kafka Producer for Job Market Data Streaming
Send job offers to Kafka topic in real-time
"""

import json
import time
import logging
from kafka import KafkaProducer
from kafka.errors import KafkaError
import pandas as pd
from pathlib import Path
import os

logger = logging.getLogger(__name__)

class JobMarketProducer:
    """Kafka producer for job market data"""

    def __init__(self, bootstrap_servers='localhost:9092', topic='jobs_topic'):
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic
        self.producer = None

    def connect(self):
        """Establish connection to Kafka"""
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda x: json.dumps(x, ensure_ascii=False).encode('utf-8'),
                key_serializer=lambda x: str(x).encode('utf-8') if x else None,
                acks='all',  # Wait for all replicas
                retries=3,
                max_in_flight_requests_per_connection=1
            )
            logger.info(f"Connected to Kafka: {self.bootstrap_servers}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Kafka: {str(e)}")
            return False

    def send_job_offer(self, job_data, key=None):
        """Send a single job offer to Kafka"""
        try:
            # Ensure data is serializable
            if isinstance(job_data, pd.Series):
                job_data = job_data.to_dict()

            # Convert numpy types to native Python types
            job_data = self._convert_to_serializable(job_data)

            future = self.producer.send(self.topic, value=job_data, key=key)

            # Wait for confirmation (optional, for debugging)
            record_metadata = future.get(timeout=10)

            logger.info(f"Sent job to topic {record_metadata.topic} partition {record_metadata.partition} offset {record_metadata.offset}")
            return True

        except KafkaError as e:
            logger.error(f"Kafka error sending job: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Error sending job: {str(e)}")
            return False

    def send_job_batch(self, jobs_data):
        """Send a batch of job offers to Kafka"""
        sent_count = 0

        for i, job in enumerate(jobs_data):
            try:
                # Use job title as key for partitioning
                key = job.get('title', f"job_{i}") if isinstance(job, dict) else f"job_{i}"

                if self.send_job_offer(job, key=key):
                    sent_count += 1
                else:
                    logger.warning(f"Failed to send job {i}")

                # Small delay to avoid overwhelming Kafka
                time.sleep(0.01)

            except Exception as e:
                logger.error(f"Error sending job {i}: {str(e)}")

        logger.info(f"Sent {sent_count}/{len(jobs_data)} jobs to Kafka")
        return sent_count

    def load_and_send_silver_data(self):
        """Load silver layer data and send to Kafka"""
        silver_path = Path(__file__).parent.parent / "data" / "silver"
        csv_file = silver_path / "all_sources_cleaned.csv"

        if not csv_file.exists():
            logger.error(f"Silver data not found: {csv_file}")
            return 0

        try:
            df = pd.read_csv(csv_file, encoding='utf-8-sig')
            logger.info(f"Loaded {len(df)} jobs from silver layer")

            # Convert DataFrame to list of dicts
            jobs_data = df.to_dict('records')

            # Send to Kafka
            sent_count = self.send_job_batch(jobs_data)

            return sent_count

        except Exception as e:
            logger.error(f"Error loading and sending data: {str(e)}")
            return 0

    def _convert_to_serializable(self, data):
        """Convert numpy/pandas types to JSON serializable types"""
        if isinstance(data, dict):
            return {k: self._convert_to_serializable(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._convert_to_serializable(item) for item in data]
        elif hasattr(data, 'item'):  # numpy types
            return data.item()
        elif pd.isna(data):  # pandas NaN
            return None
        elif isinstance(data, pd.Timestamp):
            return data.isoformat()
        else:
            return data

    def close(self):
        """Close the producer connection"""
        if self.producer:
            self.producer.close()
            logger.info("Kafka producer closed")

def main():
    """Main producer function"""
    # Kafka configuration
    kafka_host = os.getenv('KAFKA_HOST', 'localhost')
    kafka_port = os.getenv('KAFKA_PORT', '9092')
    bootstrap_servers = f"{kafka_host}:{kafka_port}"

    producer = JobMarketProducer(bootstrap_servers=bootstrap_servers)

    if not producer.connect():
        logger.error("Cannot connect to Kafka. Make sure Kafka is running.")
        return

    try:
        print("🚀 Starting Kafka Producer for Job Market Data")
        print(f"📡 Connected to Kafka: {bootstrap_servers}")
        print(f"📋 Topic: {producer.topic}")

        # Send data
        sent_count = producer.load_and_send_silver_data()

        print(f"✅ Sent {sent_count} job offers to Kafka topic '{producer.topic}'")

    except KeyboardInterrupt:
        logger.info("Producer interrupted by user")
    except Exception as e:
        logger.error(f"Producer error: {str(e)}")
    finally:
        producer.close()

if __name__ == "__main__":
    main()