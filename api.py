from flask import Flask, jsonify
from flask_cors import CORS
import mt5_engine

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for all domains (allows Vue.js to fetch data)
CORS(app)

@app.route('/api/balance', methods=['GET'])
def api_balance():
    """Endpoint to get account balance and info."""
    account = mt5_engine.get_account_info()
    
    if account:
        return jsonify({
            "success": True,
            "data": account
        }), 200
    else:
        return jsonify({
            "success": False,
            "error": "Cannot retrieve data from MT5 or MT5 is closed."
        }), 500

@app.route('/api/positions', methods=['GET'])
def api_positions():
    """Endpoint to get all open trades."""
    trades = mt5_engine.get_open_positions()
    
    return jsonify({
        "success": True,
        "count": len(trades),
        "data": trades
    }), 200

if __name__ == '__main__':
    print("🌐 Web API Server is running!")
    print("👉 Test balance: http://localhost:5000/api/balance")
    print("👉 Test positions: http://localhost:5000/api/positions")
    # debug=True allows hot-reloading if we change the code
    app.run(host='0.0.0.0', port=5000, debug=True)