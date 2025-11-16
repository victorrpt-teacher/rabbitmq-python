from flask import Flask, jsonify, request
import pika

app = Flask(__name__)

def send_message(msg):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host='localhost')
    )
    channel = connection.channel()
    channel.queue_declare(queue='victor_queue', durable=True)
    channel.basic_publish(
        exchange='',
        routing_key='victor_queue',
        body=msg
        )
    connection.close()

@app.route('/send', methods=['POST'])
def send():
    data = request.get_json()
    msg = data.get('msg', None)
    if msg:
        send_message(msg)
        return jsonify({'status': 'Message sent', 'message': msg}), 200
    else:
        return jsonify({'error': 'No message provided'}), 400

if __name__ == '__main__':
    app.run(debug=True)