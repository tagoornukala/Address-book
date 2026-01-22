from geopy.distance import geodesic
import logging

logger = logging.getLogger(__name__)

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    try:
        point1 = (lat1, lon1)
        point2 = (lat2, lon2)
        distance = geodesic(point1, point2).kilometers
        logger.info(f"Calculated distance: {distance:.2f} km")
        return distance
    except Exception as e:
        logger.error(f"Error calculating distance: {str(e)}")
        raise