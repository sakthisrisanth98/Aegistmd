"""
AegisMTD - GeoIP Service
Geolocation lookup for attack source tracking
"""

import requests
import random
from datetime import datetime

class GeoIPService:
    """GeoIP lookup service with caching and fallback"""
    
    def __init__(self):
        self.cache = {}
        self.cache_duration = 3600  # 1 hour
        
        # Fallback locations for common scenarios
        self.fallback_locations = {
            '127.0.0.1': {'country': 'Localhost', 'city': 'Local', 'lat': 0, 'lng': 0},
            '0.0.0.0': {'country': 'Unknown', 'city': 'Unknown', 'lat': 0, 'lng': 0}
        }
        
        # Simulated attack source locations (for demo/testing)
        self.attack_locations = [
            {'country': 'Russia', 'city': 'Moscow', 'lat': 55.7558, 'lng': 37.6173},
            {'country': 'China', 'city': 'Beijing', 'lat': 39.9042, 'lng': 116.4074},
            {'country': 'North Korea', 'city': 'Pyongyang', 'lat': 39.0392, 'lng': 125.7625},
            {'country': 'Iran', 'city': 'Tehran', 'lat': 35.6892, 'lng': 51.3890},
            {'country': 'Ukraine', 'city': 'Kyiv', 'lat': 50.4501, 'lng': 30.5234},
            {'country': 'Brazil', 'city': 'São Paulo', 'lat': -23.5505, 'lng': -46.6333},
            {'country': 'India', 'city': 'Mumbai', 'lat': 19.0760, 'lng': 72.8777},
            {'country': 'USA', 'city': 'New York', 'lat': 40.7128, 'lng': -74.0060},
            {'country': 'Germany', 'city': 'Berlin', 'lat': 52.5200, 'lng': 13.4050},
            {'country': 'Netherlands', 'city': 'Amsterdam', 'lat': 52.3676, 'lng': 4.9041},
            {'country': 'Romania', 'city': 'Bucharest', 'lat': 44.4268, 'lng': 26.1025},
            {'country': 'Vietnam', 'city': 'Hanoi', 'lat': 21.0285, 'lng': 105.8542}
        ]
    
    def lookup(self, ip):
        """Lookup geolocation for IP address"""
        # Check cache first
        if ip in self.cache:
            cached = self.cache[ip]
            if (datetime.now() - cached['timestamp']).seconds < self.cache_duration:
                return cached['data']
        
        # Check fallback locations
        if ip in self.fallback_locations:
            return self.fallback_locations[ip]
        
        # Check if private IP
        if self.is_private_ip(ip):
            return self.get_simulated_location(ip)
        
        # Try real GeoIP lookup
        try:
            geo_data = self.lookup_real(ip)
            if geo_data:
                self.cache[ip] = {
                    'data': geo_data,
                    'timestamp': datetime.now()
                }
                return geo_data
        except:
            pass
        
        # Fallback to simulated location
        return self.get_simulated_location(ip)
    
    def lookup_real(self, ip):
        """Lookup real geolocation using API"""
        try:
            # Try ipapi.co (free, no API key required)
            response = requests.get(f'https://ipapi.co/{ip}/json/', timeout=2)
            if response.status_code == 200:
                data = response.json()
                return {
                    'country': data.get('country_name', 'Unknown'),
                    'city': data.get('city', 'Unknown'),
                    'lat': data.get('latitude', 0),
                    'lng': data.get('longitude', 0),
                    'region': data.get('region', ''),
                    'isp': data.get('org', 'Unknown')
                }
        except:
            pass
        
        try:
            # Fallback to ip-api.com
            response = requests.get(f'http://ip-api.com/json/{ip}', timeout=2)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return {
                        'country': data.get('country', 'Unknown'),
                        'city': data.get('city', 'Unknown'),
                        'lat': data.get('lat', 0),
                        'lng': data.get('lon', 0),
                        'region': data.get('regionName', ''),
                        'isp': data.get('isp', 'Unknown')
                    }
        except:
            pass
        
        return None
    
    def get_simulated_location(self, ip):
        """Get simulated location based on IP hash"""
        # Use IP hash to consistently return same location for same IP
        hash_val = hash(ip) % len(self.attack_locations)
        location = self.attack_locations[hash_val].copy()
        
        # Add some randomness to coordinates (within 1 degree)
        location['lat'] += random.uniform(-1, 1)
        location['lng'] += random.uniform(-1, 1)
        
        return location
    
    def is_private_ip(self, ip):
        """Check if IP is private/local"""
        private_ranges = [
            '127.',
            '10.',
            '192.168.',
            '172.16.', '172.17.', '172.18.', '172.19.',
            '172.20.', '172.21.', '172.22.', '172.23.',
            '172.24.', '172.25.', '172.26.', '172.27.',
            '172.28.', '172.29.', '172.30.', '172.31.',
            '0.0.0.0'
        ]
        return any(ip.startswith(prefix) for prefix in private_ranges)
    
    def bulk_lookup(self, ip_list):
        """Lookup multiple IPs at once"""
        results = {}
        for ip in ip_list:
            results[ip] = self.lookup(ip)
        return results
    
    def get_country_stats(self, ip_list):
        """Get attack statistics by country"""
        country_counts = {}
        for ip in ip_list:
            geo = self.lookup(ip)
            country = geo.get('country', 'Unknown')
            country_counts[country] = country_counts.get(country, 0) + 1
        
        # Sort by count
        sorted_countries = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)
        return [{'country': c, 'count': n} for c, n in sorted_countries]
