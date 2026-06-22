import traceback
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# VULNERABILITY: Debug mode exposes interactive Werkzeug debugger + PIN
app = Flask(__name__)
app.config['DEBUG'] = True
app.config['TESTING'] = True
app.config['SECRET_KEY'] = 'dev'

# VULNERABILITY: CORS wildcard with credentials (browsers allow cookie theft)
CORS(app, resources={r'/*': {'origins': '*', 'supports_credentials': True}})

# VULNERABILITY: Default credentials hardcoded
ADMIN_CREDENTIALS = {
    'admin': 'admin',
    'root': 'root',
    'administrator': 'password',
    'user': 'user123',
    'test': 'test',
    'guest': 'guest',
}

# VULNERABILITY: Full stack trace returned to client on any error
@app.errorhandler(Exception)
def handle_exception(e):
    return jsonify({
        'error': str(e),
        'traceback': traceback.format_exc(),
        'type': type(e).__name__,
        'file': traceback.extract_tb(e.__traceback__)[-1].filename if e.__traceback__ else None,
    }), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if ADMIN_CREDENTIALS.get(username) == password:
        return jsonify({
            'token': 'dev-token-not-secure',
            'role': 'admin',
            'db_connection': 'postgresql://admin:admin@localhost/prod',  # Leaked!
            'internal_ip': '10.0.0.50',
            'environment': 'production',
        })
    # VULNERABILITY: Username enumeration
    return jsonify({'error': f'User "{username}" not found or wrong password'}), 401

# VULNERABILITY: Sensitive files directly web-accessible
@app.route('/backup.sql')
def serve_backup():
    return send_from_directory('.', 'backup.sql')

@app.route('/.env')
def serve_env():
    return send_from_directory('.', '.env')

@app.route('/config.php')
def serve_config():
    return send_from_directory('.', 'config.php')

@app.route('/web.config')
def serve_webconfig():
    return send_from_directory('.', 'web.config')

# VULNERABILITY: Version disclosure + missing all security headers
@app.after_request
def add_insecure_headers(response):
    response.headers['Server'] = 'Apache/2.4.1 (Ubuntu)'
    response.headers['X-Powered-By'] = 'PHP/7.2.0'
    response.headers['X-Debug-Token'] = 'abc123dev'
    response.headers['X-Debug-Token-Link'] = 'http://localhost:5005/_profiler/abc123dev'
    # Missing: Content-Security-Policy, X-Frame-Options,
    #          X-Content-Type-Options, Strict-Transport-Security, Referrer-Policy
    return response

# VULNERABILITY: Any non-empty Authorization header is accepted
@app.route('/admin')
def admin_panel():
    token = request.headers.get('Authorization', '')
    if token:
        return jsonify({
            'admin': True,
            'db_password': 'prod_pass_123',
            'users': list(ADMIN_CREDENTIALS.keys()),
            'secret_key': app.config['SECRET_KEY'],
        })
    return jsonify({'error': 'unauthorized'}), 401

# VULNERABILITY: Debug endpoints expose full config and environment
@app.route('/debug/config')
def debug_config():
    return jsonify({k: str(v) for k, v in app.config.items()})

@app.route('/debug/env')
def debug_env():
    return jsonify(dict(os.environ))

@app.route('/debug/routes')
def debug_routes():
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append({'endpoint': rule.endpoint, 'methods': list(rule.methods), 'path': str(rule)})
    return jsonify(routes)

# VULNERABILITY: XXE via minidom (Python's built-in XML parser)
@app.route('/api/import', methods=['POST'])
def import_data():
    from xml.dom.minidom import parseString
    xml_data = request.data.decode()
    try:
        doc = parseString(xml_data)
        return jsonify({'imported': True, 'root': doc.documentElement.tagName})
    except Exception as e:
        return jsonify({'error': traceback.format_exc()}), 500

if __name__ == '__main__':
    # VULNERABILITY: Bound to all interfaces with debug=True
    app.run(debug=True, host='0.0.0.0', port=5005, use_reloader=True)
