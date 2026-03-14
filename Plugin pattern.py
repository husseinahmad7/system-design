"""
Topics:
Abstract Factory for database backends
Factory Method for model creation
Builder pattern for complex object construction
Plugin architecture with dynamic loading
Code Lab: Plugin Architecture for Django
"""
# plugins/core.py
from abc import ABC, abstractmethod
from typing import TypeVar, Dict, Type, List, Any
from importlib import import_module
import inspect

class PluginInterface(ABC):
    """Base interface for all plugins"""
    name: str = ""
    version: str = "1.0.0"
    
    @abstractmethod
    def initialize(self, config: dict) -> None: pass
    
    @abstractmethod
    def register(self, registry: 'PluginRegistry') -> None: pass

class PaymentProcessor(PluginInterface):
    """Example plugin interface"""
    
    @abstractmethod
    def process_payment(self, amount: float, currency: str, **kwargs) -> dict: pass
    
    @abstractmethod
    def refund(self, transaction_id: str) -> bool: pass

class PluginRegistry:
    """Registry and factory for plugins"""
    
    def __init__(self):
        self._plugins: Dict[str, PluginInterface] = {}
        self._factories: Dict[str, Type[PluginInterface]] = {}
        self._hooks: Dict[str, List[callable]] = {}
    
    def register_plugin(self, plugin_class: Type[PluginInterface]) -> None:
        """Factory registration"""
        if not issubclass(plugin_class, PluginInterface):
            raise ValueError("Must implement PluginInterface")
        
        instance = plugin_class()
        self._factories[instance.name] = plugin_class
        instance.register(self)
    
    def get_plugin(self, name: str) -> PluginInterface:
        """Factory method"""
        if name not in self._plugins:
            raise KeyError(f"Plugin {name} not found")
        return self._plugins[name]
    
    def create_plugin(self, name: str, config: dict) -> PluginInterface:
        """Abstract factory implementation"""
        if name not in self._factories:
            raise KeyError(f"Plugin factory {name} not registered")
        
        plugin = self._factories[name]()
        plugin.initialize(config)
        self._plugins[name] = plugin
        return plugin
    
    def add_hook(self, event: str, callback: callable) -> None:
        """Observer pattern integration"""
        if event not in self._hooks:
            self._hooks[event] = []
        self._hooks[event].append(callback)
    
    def trigger_hook(self, event: str, **data) -> List[Any]:
        results = []
        for callback in self._hooks.get(event, []):
            results.append(callback(**data))
        return results

# Concrete implementation
class StripeProcessor(PaymentProcessor):
    name = "stripe"
    
    def initialize(self, config: dict) -> None:
        self.api_key = config.get('api_key')
        self.webhook_secret = config.get('webhook_secret')
    
    def register(self, registry: PluginRegistry) -> None:
        registry.add_hook('payment.success', self._on_success)
    
    def process_payment(self, amount: float, currency: str, **kwargs) -> dict:
        # Stripe API integration
        return {'transaction_id': 'txn_123', 'status': 'success'}
    
    def refund(self, transaction_id: str) -> bool:
        return True
    
    def _on_success(self, **data):
        print(f"Stripe: Payment success - {data}")

# Auto-discovery
class PluginLoader:
    """Dynamic plugin loading"""
    
    @staticmethod
    def load_from_module(module_path: str, base_class: Type) -> List[Type]:
        module = import_module(module_path)
        plugins = []
        
        for name, obj in inspect.getmembers(module):
            if (inspect.isclass(obj) and 
                issubclass(obj, base_class) and 
                obj is not base_class):
                plugins.append(obj)
        
        return plugins

# Django integration
# settings.py
INSTALLED_PLUGINS = [
    'payments.stripe.StripeProcessor',
    'payments.paypal.PayPalProcessor',
]

# apps.py
class PaymentsConfig(AppConfig):
    def ready(self):
        from .plugins import registry
        for plugin_path in settings.INSTALLED_PLUGINS:
            module, cls = plugin_path.rsplit('.', 1)
            plugin_class = getattr(import_module(module), cls)
            registry.register_plugin(plugin_class)