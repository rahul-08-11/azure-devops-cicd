from flask import Flask, jsonify, request
import os
 
app = Flask(__name__)
 
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'version': os.getenv('APP_VERSION', '1.0.0')})
 
@app.route('/api/info', methods=['GET'])
def get_info():
    return jsonify({
        'app': 'Azure DevOps Demo',
        'environment': os.getenv('ENVIRONMENT', 'Local')
    })

@app.route('/api/greet', methods=['GET'])
def greet():
    name = request.args.get('name', 'World')  
    return jsonify({'message': f'Hello, {name}!' })

@app.route('/api/version', methods=['GET'])
def version():
    environment = os.environ.get('ENVIRONMENT', 'Unknown')
    return jsonify({
        'version': '2.0.0',
        'environment': environment,
        'released_at': '2025-04-05 13:50:00'
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
