# RabbitMQ Message Queue Demo

A minimal Flask API that publishes JSON payloads to RabbitMQ and a companion worker that consumes those messages and prints them to stdout. Use it as a template for experimenting with producer/consumer workflows or as a starting point for a larger messaging service.

## Components

- **Flask producer (`app.py`)** – exposes `POST /send` to accept `{"msg": "..."}` payloads and publishes them to RabbitMQ using `victor_queue`.
- **RabbitMQ broker** – expected to run locally on the default port; queues are declared as durable.
- **Worker consumer (`worker.py`)** – listens to `victor_queue` and logs every message body as soon as it arrives.

## Prerequisites

- Python 3.10+
- Running RabbitMQ server reachable at `localhost`
- Optional but recommended: virtual environment (`python -m venv .venv`)
- Dependencies listed in `requirements.txt` (Flask, pika, etc.)

## Setup

1. Clone the repository and move into it.
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the stack

1. Ensure the RabbitMQ service is up (`rabbitmq-server start` or via your OS service manager).
2. **Start the worker** (consumes messages):
   ```bash
   python worker.py
   ```
   You should see “Waiting for messages. To exit press CTRL+C”.
3. **Start the API** (publishes messages):
   ```bash
   python app.py
   ```
   Flask listens on http://127.0.0.1:5000 by default.
4. **Send a test message**:
   ```bash
   curl -X POST http://127.0.0.1:5000/send \
        -H "Content-Type: application/json" \
        -d '{"msg": "hello from curl"}'
   ```
   Successful responses look like:
   ```json
   {
     "status": "Message sent",
     "message": "hello from curl"
   }
   ```
   The worker terminal logs `Received message: hello from curl`.

## API reference

### `POST /send`

- **Body**: JSON object with a `msg` string; other keys are ignored.
- **200 OK**: `{ "status": "Message sent", "message": "<echoed message>" }`.
- **400 Bad Request**: `{ "error": "No message provided" }` when `msg` is missing or empty.
- No authentication is implemented; secure or extend as needed.

## Message flow

1. `POST /send` validates the incoming payload and passes `msg` to `send_message`.
2. `send_message` opens a blocking RabbitMQ connection, declares the durable queue `victor_queue`, and publishes the message body.
3. `worker.py` declares the same queue, consumes with `auto_ack=True`, and prints the decoded body immediately.

## Customization

- **Queue name**: update `victor_queue` in both `app.py` and `worker.py`.
- **RabbitMQ host/port**: adjust the `pika.ConnectionParameters` in both files if the broker is remote or requires TLS/credentials.
- **Message persistence**: set `delivery_mode=2` when publishing or enable publisher confirms if you need disk persistence.

## Troubleshooting

- `pika.exceptions.AMQPConnectionError`: ensure RabbitMQ is running and reachable (firewall/port 5672).
- API returns 500: confirm the broker is accepting connections while the API publishes.
- Worker stops consuming: restart it (`CTRL+C`, then `python worker.py`) or review RabbitMQ logs for errors.

## Next steps

- Containerize the producer, worker, and RabbitMQ for reproducible deployments.
- Replace the worker print statement with business logic, database writes, or background processing.
- Add automated tests (e.g., pytest with a mocked broker) before evolving this into production code.
