"""
Topics:
Adapting external APIs to internal interfaces
Facade pattern for complex subsystems
Proxy pattern for lazy loading and access control
Decorator pattern for view functionality
Code Lab: API Adapter Pattern
"""
# adapters.py
from abc import ABC, abstractmethod
from typing import Dict, Any, List
import requests
from dataclasses import dataclass

@dataclass
class WeatherData:
    temperature: float
    humidity: float
    description: str
    city: str

class WeatherProvider(ABC):
    """Target interface"""
    
    @abstractmethod
    def get_current(self, city: str) -> WeatherData: pass
    
    @abstractmethod
    def get_forecast(self, city: str, days: int) -> List[WeatherData]: pass

# Adaptee 1: OpenWeatherMap
class OpenWeatherAPI:
    """Third-party API with incompatible interface"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    def weather(self, q: str, units: str = "metric") -> dict:
        return requests.get(
            f"{self.base_url}/weather",
            params={"q": q, "units": units, "appid": self.api_key}
        ).json()

# Adapter 1
class OpenWeatherAdapter(WeatherProvider):
    def __init__(self, api_key: str):
        self._adaptee = OpenWeatherAPI(api_key)
    
    def get_current(self, city: str) -> WeatherData:
        raw = self._adaptee.weather(city)
        return WeatherData(
            temperature=raw['main']['temp'],
            humidity=raw['main']['humidity'],
            description=raw['weather'][0]['description'],
            city=raw['name']
        )
    
    def get_forecast(self, city: str, days: int) -> List[WeatherData]:
        # Implementation
        pass

# Adaptee 2: WeatherAPI.com
class WeatherAPICom:
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def current(self, location: str, aqi: str = "no") -> dict:
        # Different endpoint, different structure
        pass

# Facade for weather services with caching and fallback
class WeatherServiceFacade:
    """Unified interface with caching, fallback, and aggregation"""
    
    def __init__(self):
        self._providers: List[WeatherProvider] = []
        self._cache = {}  # Redis in production
        self._circuit_breakers = {}
    
    def add_provider(self, provider: WeatherProvider, priority: int = 0):
        self._providers.append((priority, provider))
        self._providers.sort(key=lambda x: x[0])
    
    def get_weather(self, city: str, strategy: str = "fallback") -> WeatherData:
        """
        Strategies: fallback, aggregate, fastest
        """
        cache_key = f"weather:{city}"
        
        # Check cache (Proxy pattern)
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        if strategy == "fallback":
            result = self._fallback_strategy(city)
        elif strategy == "aggregate":
            result = self._aggregate_strategy(city)
        else:
            result = self._fastest_strategy(city)
        
        self._cache[cache_key] = result
        return result
    
    def _fallback_strategy(self, city: str) -> WeatherData:
        for priority, provider in self._providers:
            try:
                if self._circuit_breakers.get(provider, True):
                    return provider.get_current(city)
            except Exception as e:
                self._circuit_breakers[provider] = False
                continue
        raise Exception("All providers failed")

# Django Proxy Model for access control
class SecureUserProxy:
    """Proxy for User model with access logging"""
    
    def __init__(self, user):
        self._user = user
        self._access_log = []
    
    def __getattr__(self, name):
        self._access_log.append({
            'field': name,
            'timestamp': timezone.now(),
            'user': self._user.id
        })
        
        # Check permissions
        if name in ['ssn', 'salary']:
            if not self._user.has_perm('view_sensitive_data'):
                raise PermissionDenied("Access to sensitive data denied")
        
        return getattr(self._user, name)
    
    def get_access_log(self):
        return self._access_log

# Usage in views
class UserProfileView(APIView):
    def get(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        secure_user = SecureUserProxy(user)
        
        # Access is logged and controlled
        data = {
            'username': secure_user.username,
            'email': secure_user.email,
            # 'ssn' would raise if no permission
        }
        return Response(data)