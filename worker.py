import pika

queue_name = 'victor_queue'

def callback(ch, method, properties, body):
    print(f"Received message: {body.decode()}")

def main():
    # connection
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host='localhost')
    )

    # channel
    channel = connection.channel()
    channel.queue_declare(queue=queue_name, durable=True)

    print('Waiting for messages. To exit press CTRL+C')

    channel.basic_consume(
        queue=queue_name,
        on_message_callback=callback,
        auto_ack=True
    )

    # consuming
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print("Stopping consumption...")
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    main()