charging_stations = {
    "Bangalore": "MG Road Charging Station",
    "Mysore": "Mysore Central Charging Station",
    "Chennai": "T Nagar Charging Hub",
    "Hyderabad": "Banjara Hills Charging Station"
}

def suggest_charging(city):

    return charging_stations.get(
        city,
        "Nearby charging station not found"
    )