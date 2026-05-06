"""
AegisMTD GeoIP Service
Provides geographic location data for IP addresses.
"""

from __future__ import annotations

from typing import Dict, Any, List
import ipaddress
import time

import requests


class GeoIPService:
    """Provides geographic location data for IP addresses."""

    def __init__(self):
        self.fallback_locations = {
            '45.142.212.61': {'country': 'Russia', 'city': 'Moscow', 'lat': 55.7558, 'lng': 37.6173},
            '185.220.101.32': {'country': 'Netherlands', 'city': 'Amsterdam', 'lat': 52.3676, 'lng': 4.9041},
            '103.253.145.28': {'country': 'China', 'city': 'Beijing', 'lat': 39.9042, 'lng': 116.4074},
            '91.219.237.244': {'country': 'Ukraine', 'city': 'Kyiv', 'lat': 50.4501, 'lng': 30.5234},
            '194.67.93.18': {'country': 'Romania', 'city': 'Bucharest', 'lat': 44.4268, 'lng': 26.1025},
            '177.54.144.66': {'country': 'Brazil', 'city': 'Sao Paulo', 'lat': -23.5505, 'lng': -46.6333},
            '202.134.4.210': {'country': 'Vietnam', 'city': 'Ho Chi Minh City', 'lat': 10.8231, 'lng': 106.6297},
            '41.77.136.250': {'country': 'Nigeria', 'city': 'Lagos', 'lat': 6.5244, 'lng': 3.3792},
            '195.154.146.35': {'country': 'France', 'city': 'Paris', 'lat': 48.8566, 'lng': 2.3522},
            '23.129.64.218': {'country': 'USA', 'city': 'New York', 'lat': 40.7128, 'lng': -74.0060},
        }
        self.lookup_cache: Dict[str, Dict[str, Any]] = {}
        self.cache_ttl_seconds = 60 * 60 * 6
        print(" GeoIP Service initialized")

    def lookup(self, ip: str) -> Dict[str, Any]:
        """Lookup geographic information for an IP address."""
        if not ip:
            return self._get_default_location()

        ip = ip.strip()

        if ip in self.lookup_cache and not self._is_cache_expired(self.lookup_cache[ip]):
            return self.lookup_cache[ip]['value']

        try:
            if ip in self.fallback_locations:
                result = self._normalize_location(self.fallback_locations[ip], ip)
                self._cache(ip, result)
                return result

            ip_obj = ipaddress.ip_address(ip)
            if self._is_local_or_private(ip_obj):
                result = self._local_location(ip_obj)
                self._cache(ip, result)
                return result

            result = self._lookup_remote(ip)
            self._cache(ip, result)
            return result
        except ValueError:
            result = self._get_default_location()
            self._cache(ip, result)
            return result
        except Exception as exc:
            print(f" GeoIP lookup error: {exc}")
            result = self._get_default_location()
            self._cache(ip, result)
            return result

    def _lookup_remote(self, ip: str) -> Dict[str, Any]:
        """Use public GeoIP providers for a real lookup."""
        providers = (
            (
                f'https://ipapi.co/{ip}/json/',
                self._parse_ipapi_response,
            ),
            (
                f'https://ipwho.is/{ip}',
                self._parse_ipwhois_response,
            ),
        )

        for url, parser in providers:
            try:
                response = requests.get(url, timeout=3)
                if not response.ok:
                    continue
                data = response.json()
                parsed = parser(data)
                if parsed:
                    return parsed
            except Exception:
                continue

        return self._get_default_location()

    def _parse_ipapi_response(self, data: Dict[str, Any]) -> Dict[str, Any] | None:
        if not data or data.get('error'):
            return None

        lat = data.get('latitude')
        lng = data.get('longitude')
        if lat is None or lng is None:
            return None

        return self._normalize_location({
            'country': data.get('country_name') or data.get('country') or 'Unknown',
            'city': data.get('city') or data.get('region') or 'Unknown',
            'lat': float(lat),
            'lng': float(lng),
        })

    def _parse_ipwhois_response(self, data: Dict[str, Any]) -> Dict[str, Any] | None:
        if not data or not data.get('success'):
            return None

        lat = data.get('latitude')
        lng = data.get('longitude')
        if lat is None or lng is None:
            return None

        return self._normalize_location({
            'country': data.get('country') or 'Unknown',
            'city': data.get('city') or data.get('region') or 'Unknown',
            'lat': float(lat),
            'lng': float(lng),
        })

    def _normalize_location(self, location: Dict[str, Any], ip: str | None = None) -> Dict[str, Any]:
        normalized = {
            'country': location.get('country') or 'Unknown',
            'city': location.get('city') or 'Unknown',
            'lat': float(location.get('lat', 0.0) or 0.0),
            'lng': float(location.get('lng', 0.0) or 0.0),
        }
        if ip:
            normalized['ip'] = ip
        return normalized

    def _local_location(self, ip_obj: ipaddress._BaseAddress) -> Dict[str, Any]:
        label = 'Local / Internal'
        if ip_obj.is_loopback:
            label = 'Loopback / Localhost'
        elif ip_obj.is_private:
            label = 'Private Network'

        return {
            'country': label,
            'city': label,
            'lat': 0.0,
            'lng': 0.0,
        }

    def _is_local_or_private(self, ip_obj: ipaddress._BaseAddress) -> bool:
        return (
            ip_obj.is_loopback or
            ip_obj.is_private or
            ip_obj.is_reserved or
            ip_obj.is_link_local or
            ip_obj.is_multicast or
            ip_obj.is_unspecified
        )

    def _cache(self, ip: str, value: Dict[str, Any]) -> None:
        self.lookup_cache[ip] = {
            'stored_at': time.time(),
            'value': value,
        }

    def _is_cache_expired(self, cache_entry: Dict[str, Any]) -> bool:
        stored_at = cache_entry.get('stored_at', 0)
        return (time.time() - stored_at) > self.cache_ttl_seconds

    def _get_default_location(self) -> Dict[str, Any]:
        return {
            'country': 'Unknown',
            'city': 'Unknown',
            'lat': 0.0,
            'lng': 0.0,
        }

    def get_globe_data(self, attacks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Convert attack data to globe visualization format."""
        try:
            globe_data = []
            for attack in attacks:
                source_ip = attack.get('source_ip', '')
                geo_data = self.lookup(source_ip)
                globe_point = {
                    'ip': source_ip,
                    'lat': geo_data['lat'],
                    'lng': geo_data['lng'],
                    'country': geo_data['country'],
                    'city': geo_data['city'],
                    'attack_type': attack.get('attack_type', 'Unknown'),
                    'severity': attack.get('severity', 'MEDIUM'),
                    'risk_score': attack.get('risk_score', 50),
                    'timestamp': attack.get('created_at', attack.get('timestamp', '')),
                }
                globe_data.append(globe_point)
            return globe_data
        except Exception as exc:
            print(f" Globe data conversion error: {exc}")
            return []

    def get_country_stats(self, attacks: List[Dict[str, Any]]) -> Dict[str, int]:
        """Get attack statistics by country."""
        try:
            country_counts: Dict[str, int] = {}
            for attack in attacks:
                source_ip = attack.get('source_ip', '')
                geo_data = self.lookup(source_ip)
                country = geo_data['country']
                country_counts[country] = country_counts.get(country, 0) + 1
            return country_counts
        except Exception as exc:
            print(f" Country stats error: {exc}")
            return {}

    def get_geoip_stats(self) -> Dict[str, Any]:
        return {
            'fallback_locations': len(self.fallback_locations),
            'cache_entries': len(self.lookup_cache),
            'service_status': 'active',
        }
