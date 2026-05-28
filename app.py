from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route('/')
def index():
    return jsonify({'service': 'user-api', 'version': '1.0.0', 'status': 'running'})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200

@app.route('/users')
def users():
    return jsonify({'users': [
        {'id': 1, 'name': 'Viswa Teja', 'role': 'SRE Engineer'},
        {'id': 2, 'name': 'John Doe',   'role': 'DevOps Engineer'},
    ]})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
