#!/usr/bin/env python3
"""
Kafka Consumer for Job Market Data Streaming
Consume job offers from Kafka topic and process them
"""

import json
import logging
from kafka import KafkaConsumer
from kafka.errors import KafkaError
import pandas as pd
from pathlib import Path
import os
import time

logger = logging.getLogger(__name__)

class JobMarketConsumer:
    """Kafka consumer for job market data"""

    def __init__(self, bootstrap_servers='localhost:9092', topic='jobs_topic', group_id='job_market_consumers'):
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic
        self.group_id = group_id
        self.consumer = None
        self.consumed_jobs = []

    def connect(self):
        """Establish connection to Kafka"""
        try:
            self.consumer = KafkaConsumer(
                self.topic,
                bootstrap_servers=self.bootstrap_servers,
                group_id=self.group_id,
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                key_deserializer=lambda x: x.decode('utf-8') if x else None,
                auto_offset_reset='earliest',  # Start from beginning if no offset
                enable_auto_commit=True,
                auto_commit_interval_ms=1000,
                consumer_timeout_ms=10000  # Stop after 10 seconds of no messages
            )
            logger.info(f"Connected to Kafka: {self.bootstrap_servers}")
            logger.info(f"Subscribed to topic: {self.topic}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Kafka: {str(e)}")
            return False

    def consume_messages(self, max_messages=None, timeout=30):
        """Consume messages from Kafka topic"""
        if not self.consumer:
            logger.error("Consumer not connected")
            return 0

        consumed_count = 0
        start_time = time.time()

        try:
            print(f"👂 Listening for messages on topic '{self.topic}'...")
            print("Press Ctrl+C to stop consuming")

            for message in self.consumer:
                try:
                    # Extract message data
                    job_data = message.value
                    key = message.key
                    partition = message.partition
                    offset = message.offset

                    # Store consumed job
                    self.consumed_jobs.append(job_data)

                    consumed_count += 1

                    # Log consumption
                    title = job_data.get('title', 'Unknown')
                    source = job_data.get('source', 'Unknown')
                    logger.info(f"Consumed job {consumed_count}: '{title}' from {source} (partition: {partition}, offset: {offset})")

                    # Print progress
                    if consumed_count % 10 == 0:
                        print(f"📨 Consumed {consumed_count} jobs...")

                    # Check if we've reached the limit
                    if max_messages and consumed_count >= max_messages:
                        logger.info(f"Reached maximum messages limit: {max_messages}")
                        break

                    # Check timeout
                    if time.time() - start_time > timeout:
                        logger.info(f"Consumption timeout reached: {timeout} seconds")
                        break

                except json.JSONDecodeError as e:
                    logger.error(f"Failed to decode message: {str(e)}")
                    continue
                except Exception as e:
                    logger.error(f"Error processing message: {str(e)}")
                    continue

        except KeyboardInterrupt:
            logger.info("Consumption interrupted by user")
        except Exception as e:
            logger.error(f"Error during consumption: {str(e)}")

        logger.info(f"Consumption complete: {consumed_count} messages consumed")
        return consumed_count

    def save_consumed_data(self):
        """Save consumed data to file"""
        if not self.consumed_jobs:
            logger.warning("No data to save")
            return False

        try:
            # Create DataFrame
            df = pd.DataFrame(self.consumed_jobs)

            # Save to data/streaming directory
            streaming_path = Path(__file__).parent.parent / "data" / "streaming"
            streaming_path.mkdir(parents=True, exist_ok=True)

            timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")

            csv_path = streaming_path / f"consumed_jobs_{timestamp}.csv"
            json_path = streaming_path / f"consumed_jobs_{timestamp}.json"

            # Save CSV
            df.to_csv(csv_path, index=False, encoding='utf-8-sig')

            # Save JSON
            df.to_json(json_path, orient='records', indent=2, date_format='iso', force_ascii=False)

            logger.info(f"Saved {len(df)} consumed jobs to {streaming_path}")
            print(f"💾 Saved {len(df)} consumed jobs to streaming data")

            return True

        except Exception as e:
            logger.error(f"Error saving consumed data: {str(e)}")
            return False

    def get_consumption_stats(self):
        """Get statistics about consumed data"""
        if not self.consumed_jobs:
            return {}

        df = pd.DataFrame(self.consumed_jobs)

        stats = {
            'total_jobs': len(df),
            'sources': df['source'].value_counts().to_dict() if 'source' in df.columns else {},
            'companies': df['company'].nunique() if 'company' in df.columns else 0,
            'locations': df['location'].value_counts().head(5).to_dict() if 'location' in df.columns else {},
            'contract_types': df['contract_type'].value_counts().to_dict() if 'contract_type' in df.columns else {}
        }

        return stats

    def print_stats(self):
        """Print consumption statistics"""
        stats = self.get_consumption_stats()

        if not stats:
            print("📊 No consumption statistics available")
            return

        print("\n📊 Consumption Statistics:")
        print("=" * 40)
        print(f"Total jobs consumed: {stats['total_jobs']}")
        print(f"Unique companies: {stats['companies']}")

        if stats['sources']:
            print("\nJobs by source:")
            for source, count in stats['sources'].items():
                print(f"  • {source}: {count}")

        if stats['locations']:
            print("\nTop locations:")
            for location, count in stats['locations'].items():
                print(f"  • {location}: {count}")

        if stats['contract_types']:
            print("\nContract types:")
            for contract, count in stats['contract_types'].items():
                print(f"  • {contract}: {count}")

    def close(self):
        """Close the consumer connection"""
        if self.consumer:
            self.consumer.close()
            logger.info("Kafka consumer closed")

def main():
    """Main consumer function"""
    # Kafka configuration
    kafka_host = os.getenv('KAFKA_HOST', 'localhost')
    kafka_port = os.getenv('KAFKA_PORT', '9092')
    bootstrap_servers = f"{kafka_host}:{kafka_port}"

    consumer = JobMarketConsumer(bootstrap_servers=bootstrap_servers)

    if not consumer.connect():
        logger.error("Cannot connect to Kafka. Make sure Kafka is running.")
        return

    try:
        print("🚀 Starting Kafka Consumer for Job Market Data")
        print(f"📡 Connected to Kafka: {bootstrap_servers}")
        print(f"📋 Topic: {consumer.topic}")

        # Consume messages
        consumed_count = consumer.consume_messages()

        print(f"✅ Consumed {consumed_count} job offers from Kafka")

        # Save data
        if consumed_count > 0:
            consumer.save_consumed_data()
            consumer.print_stats()

    except KeyboardInterrupt:
        logger.info("Consumer interrupted by user")
    except Exception as e:
        logger.error(f"Consumer error: {str(e)}")
    finally:
        consumer.close()

if __name__ == "__main__":
    main()