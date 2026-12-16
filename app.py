import json
import logging
import math
import time
from flask import Flask, jsonify, request, g, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger('converter')
requests = Counter('api_requests_total', 'API requests', ['endpoint', 'status'])
latency = Histogram('api_request_duration_seconds', 'Request duration', ['endpoint'])

@app.before_request
def start_timer():
    g.started = time.monotonic()

@app.after_request
def observe(response):
    endpoint = request.endpoint or 'unknown'
    if endpoint != 'metrics':
        duration = time.monotonic() - g.started
        requests.labels(endpoint, str(response.status_code)).inc()
        latency.labels(endpoint).observe(duration)
        level = logging.ERROR if response.status_code >= 500 else logging.WARNING if response.status_code >= 400 else logging.INFO
        logger.log(level, json.dumps({'timestamp': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'level': logging.getLevelName(level), 'endpoint': endpoint, 'status': response.status_code, 'duration_ms': round(duration * 1000, 2)}))
    return response

@app.get('/health')
def health():
    return jsonify(status='healthy')

@app.get('/convert')
def convert():
    try:
        celsius = float(request.args['celsius'])
        fahrenheit = celsius * 9 / 5 + 32
        if not math.isfinite(celsius) or not math.isfinite(fahrenheit):
            raise ValueError()
    except (KeyError, ValueError):
        return jsonify(error='Invalid temperature'), 400
    return jsonify(celsius=celsius, fahrenheit=fahrenheit)

@app.get('/fail')
def fail():
    return jsonify(error='Simulated failure'), 500

@app.get('/metrics')
def metrics():
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
