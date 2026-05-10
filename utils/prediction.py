def calculate_range(battery, speed, road_surface):

    battery_capacity = 50
    remaining_energy = battery_capacity * (battery / 100)

    # Road factors
    if road_surface == "Smooth":
        factor = 0.85
    elif road_surface == "Normal":
        factor = 1.0
    elif road_surface == "Rough":
        factor = 1.3
    else:
        factor = 1.0

    # Energy calculation
    energy_per_km = (0.12 + speed * 0.0025) * factor

    range_km = remaining_energy / energy_per_km

    return round(range_km, 2)