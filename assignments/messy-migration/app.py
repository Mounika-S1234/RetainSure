from flask import Flask, request, jsonify, redirect, abort
import string
import random
import time
import re

app = Flask(__name__)

# In-memory store: short_code -> {url, clicks, created_at}
url_store = {}

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

def is_valid_url(url):
    # Simple URL validation
    regex = re.compile(
        r'^(https?://)'
        r'([A-Za-z0-9-]+\.)+[A-Za-z]{2,}'
        r'(:\d+)?(/.*)?$'
    )
    return re.match(regex, url) is not None

@app.route('/')
def health():
    return jsonify({'status': 'healthy', 'service': 'URL Shortener API'})

@app.route('/api/shorten', methods=['POST'])
def shorten():
    data = request.get_json()
    url = data.get('url')
    if not url or not is_valid_url(url):
        return jsonify({'error': 'Invalid URL'}), 400

    # Generate unique code
    for _ in range(5):
        code = generate_code()
        if code not in url_store:
            break
    else:
        return jsonify({'error': 'Could not generate code'}), 500

    url_store[code] = {
        'url': url,
        'clicks': 0,
        'created_at': time.strftime('%Y-%m-%dT%H:%M:%S')
    }
    return jsonify({
        'short_code': code,
        'short_url': f'{request.host_url}{code}'
    }), 201

@app.route('/<code>')
def redirect_code(code):
    entry = url_store.get(code)
    if not entry:
        abort(404)
    entry['clicks'] += 1
    return redirect(entry['url'])

@app.route('/api/stats/<code>')
def stats(code):
    entry = url_store.get(code)
    if not entry:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({
        'url': entry['url'],
        'clicks': entry['clicks'],
        'created_at': entry['created_at']
    })