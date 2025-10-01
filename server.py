from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

# Initialize the Flask app
app = Flask(__name__)
# Enable CORS (Cross-Origin Resource Sharing) to allow the frontend to communicate with this backend
CORS(app)

# --- IN-MEMORY DATABASE (replaces the old mock data) ---
db = {
    "users": [
        {"id": 1, "name": 'Sharath', "email": 'sharath@gmail.com', "password": '123456', "avatarUrl": 'https://placehold.co/100x100/e0e7ff/3730a3?text=S'}
    ],
    "providers": [
        {"id": 101, "name": 'Bob The Mechanic', "email": 'provider@test.com', "password": '123', "available": True, "avatarUrl": 'https://placehold.co/100x100/d1fae5/166534?text=B'}
    ],
    "requests": [
        {"id": 1001, "userId": 1, "providerId": 101, "problem": 'Flat Tyre', "vehicle": 'SUV', "location": 'Near City Park', "status": 'Completed', "timestamp": datetime.now().isoformat(), "imageUrl": 'https://placehold.co/600x400/3b82f6/ffffff?text=SUV'},
        {"id": 1002, "userId": 1, "providerId": 101, "problem": 'Out of Fuel', "vehicle": 'Sedan', "location": 'Highway 5, Exit 22', "status": 'Accepted', "timestamp": datetime.now().isoformat(), "imageUrl": 'https://placehold.co/600x400/ef4444/ffffff?text=Sedan'},
        {"id": 1003, "userId": 1, "providerId": 101, "problem": 'Battery Jumpstart', "vehicle": 'Motorcycle', "location": 'Downtown Square', "status": 'Completed', "timestamp": datetime.now().isoformat(), "imageUrl": 'https://placehold.co/600x400/22c55e/ffffff?text=Motorcycle'}
    ]
}

vehicle_image_map = {
    'Sedan': 'https://placehold.co/600x400/ef4444/ffffff?text=Sedan',
    'SUV': 'https://placehold.co/600x400/3b82f6/ffffff?text=SUV',
    'Motorcycle': 'https://placehold.co/600x400/22c55e/ffffff?text=Motorcycle',
    'Truck': 'https://placehold.co/600x400/f97316/ffffff?text=Truck'
}

next_request_id = 1004

# --- API ENDPOINTS ---

@app.route('/login', methods=['POST'])
def login():
    """Handles user and provider login."""
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    # Check for user
    for user in db['users']:
        if user['email'] == email and user['password'] == password:
            return jsonify({"status": "success", "userType": "user", "user": user})

    # Check for provider
    for provider in db['providers']:
        if provider['email'] == email and provider['password'] == password:
            return jsonify({"status": "success", "userType": "provider", "user": provider})

    return jsonify({"status": "error", "message": "Invalid credentials"}), 401

@app.route('/requests/<int:user_id>', methods=['GET'])
def get_user_requests(user_id):
    """Gets all requests for a specific user."""
    user_requests = [req for req in db['requests'] if req['userId'] == user_id]
    # Add provider info to each request
    for req in user_requests:
        if req.get('providerId'):
            provider = next((p for p in db['providers'] if p['id'] == req['providerId']), None)
            req['provider'] = provider
    return jsonify(sorted(user_requests, key=lambda x: x['timestamp'], reverse=True))


@app.route('/requests/provider/<int:provider_id>', methods=['GET'])
def get_provider_jobs(provider_id):
    """Gets all jobs assigned to a specific provider."""
    provider_jobs = [req for req in db['requests'] if req['providerId'] == provider_id]
    for job in provider_jobs:
         user = next((u for u in db['users'] if u['id'] == job['userId']), None)
         job['user'] = user
    return jsonify(sorted(provider_jobs, key=lambda x: x['timestamp'], reverse=True))

@app.route('/requests/pending', methods=['GET'])
def get_pending_requests():
    """Gets all pending requests for providers to view."""
    pending_requests = [req for req in db['requests'] if req['status'] == 'Pending']
    for req in pending_requests:
        user = next((u for u in db['users'] if u['id'] == req['userId']), None)
        req['user'] = user
    return jsonify(pending_requests)

@app.route('/request', methods=['POST'])
def create_request():
    """Creates a new service request."""
    global next_request_id
    data = request.get_json()
    
    new_request = {
        "id": next_request_id,
        "userId": data.get('userId'),
        "providerId": None,
        "problem": data.get('problem'),
        "vehicle": data.get('vehicle'),
        "location": data.get('location'),
        "status": 'Pending',
        "timestamp": datetime.now().isoformat(),
        "imageUrl": vehicle_image_map.get(data.get('vehicle'), 'https://placehold.co/600x400/cccccc/ffffff?text=Vehicle')
    }
    db['requests'].insert(0, new_request)
    next_request_id += 1
    return jsonify({"status": "success", "request": new_request}), 201

@app.route('/request/<int:request_id>/<action>', methods=['POST'])
def update_request_status(request_id, action):
    """Updates a request's status (accept, complete, cancel)."""
    req_to_update = next((r for r in db['requests'] if r['id'] == request_id), None)
    if not req_to_update:
        return jsonify({"status": "error", "message": "Request not found"}), 404

    if action == 'accept':
        data = request.get_json()
        provider_id = data.get('providerId')
        req_to_update['status'] = 'Accepted'
        req_to_update['providerId'] = provider_id
    elif action == 'complete':
        req_to_update['status'] = 'Completed'
    elif action == 'cancel':
        req_to_update['status'] = 'Cancelled'
    else:
        return jsonify({"status": "error", "message": "Invalid action"}), 400

    return jsonify({"status": "success", "request": req_to_update})


if __name__ == '__main__':
    # Runs the Flask server on http://127.0.0.1:5000
    app.run(debug=True)
