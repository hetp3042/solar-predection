from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import random
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Mock data for city information (latitude, optimal tilt, state)
city_data = {
    "ahmedabad": {"lat": 23.0225, "optimal_tilt": 23, "state": "Gujarat"},
    "mumbai": {"lat": 19.0760, "optimal_tilt": 19, "state": "Maharashtra"},
    "delhi": {"lat": 28.7041, "optimal_tilt": 28, "state": "Delhi"},
    "bangalore": {"lat": 12.9716, "optimal_tilt": 13, "state": "Karnataka"},
    "chennai": {"lat": 13.0827, "optimal_tilt": 13, "state": "Tamil Nadu"},
    "hyderabad": {"lat": 17.3850, "optimal_tilt": 17, "state": "Telangana"},
    "pune": {"lat": 18.5204, "optimal_tilt": 18, "state": "Maharashtra"},
    "jaipur": {"lat": 26.9124, "optimal_tilt": 27, "state": "Rajasthan"},
    "surat": {"lat": 21.1702, "optimal_tilt": 21, "state": "Gujarat"},
    "gandhinagar": {"lat": 23.2156, "optimal_tilt": 23, "state": "Gujarat"},
    "vadodara": {"lat": 22.3072, "optimal_tilt": 22, "state": "Gujarat"},
    "rajkot": {"lat": 22.3039, "optimal_tilt": 22, "state": "Gujarat"}
}

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        
        # Extract parameters
        city = data.get('city', 'bangalore')
        tilt = float(data.get('tilt', 13))
        azimuth = float(data.get('azimuth', 180))
        area = float(data.get('area', 10))
        temperature = float(data.get('temperature', 28))
        humidity = float(data.get('humidity', 65))
        cloud_cover = float(data.get('cloud_cover', 30))
        
        # Validate inputs
        if city not in city_data:
            return jsonify({"error": "City not found"}), 400
        
        if area <= 0:
            return jsonify({"error": "Panel area must be positive"}), 400
        
        # Get city information
        city_info = city_data[city]
        optimal_tilt = city_info["optimal_tilt"]
        
        # Calculate optimal azimuth (south-facing in northern hemisphere)
        optimal_azimuth = 180  # South-facing
        
        # Base solar potential calculation (kWh per m² per day)
        # This is a simplified model - real models would be more complex
        base_potential = 5.0  # Base kWh/m²/day
        
        # Adjust for tilt (optimal is latitude)
        tilt_factor = 1 - (abs(tilt - optimal_tilt) / 90) * 0.3
        
        # Adjust for azimuth (optimal is 180°)
        azimuth_factor = 1 - (abs(azimuth - optimal_azimuth) / 180) * 0.2
        
        # Adjust for temperature (25°C is ideal)
        temp_factor = 1 - (abs(temperature - 25) / 50) * 0.1
        
        # Adjust for humidity
        humidity_factor = 1 - (humidity / 100) * 0.1
        
        # Adjust for cloud cover
        cloud_factor = 1 - (cloud_cover / 100) * 0.6
        
        # Calculate total production
        production = base_potential * area * tilt_factor * azimuth_factor * temp_factor * humidity_factor * cloud_factor
        
        # Round to 2 decimal places
        production = round(production, 2)
        
        # Calculate potential improvement with optimal settings
        optimal_production = base_potential * area * (1 - (humidity / 100) * 0.1) * (1 - (cloud_cover / 100) * 0.6)
        improvement = ((optimal_production - production) / production) * 100 if production > 0 else 0
        improvement = round(max(improvement, 0), 1)  # Ensure non-negative
        
        # Format city name for display
        formatted_city = city.capitalize()
        
        # Prepare response
        response = {
            "location": formatted_city,
            "state": city_info["state"],
            "prediction": production,
            "optimal_tilt": optimal_tilt,
            "optimal_azimuth": optimal_azimuth,
            "potential_improvement": improvement
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    app.run(debug=True, port=5000)