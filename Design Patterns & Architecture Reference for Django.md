# 📚 The Complete Design Patterns & Architecture Reference for Python/Django
## A Developer's Encyclopedia: From Theory to Production

---

# PART I: FOUNDATIONS & PHILOSOPHY

## 1. Understanding Design Patterns in Modern Python

### 1.1 The Pattern Decision Framework

Before implementing any pattern, use this decision tree:

```
START: What problem are you solving?
│
├─► Creating objects flexibly? → Creational Patterns
│   ├─► Single instance needed? → Singleton
│   ├─► Complex object construction? → Builder
│   ├─► Family of related objects? → Abstract Factory
│   └─► Subclass decides instance? → Factory Method
│
├─► Structuring relationships between classes? → Structural Patterns
│   ├─► Unified interface to subsystem? → Facade
│   ├─► Alternative interface needed? → Adapter
│   ├─► Tree structure with composites? → Composite
│   ├─► Add responsibilities dynamically? → Decorator
│   └─► Abstraction/Implementation decoupling? → Bridge
│
├─► Managing algorithms or communication? → Behavioral Patterns
│   ├─► Algorithm variations needed? → Strategy
│   ├─► State-dependent behavior? → State
│   ├─► One-to-many dependency? → Observer
│   ├─► Request handling chain? → Chain of Responsibility
│   └─► Algorithm skeleton with variations? → Template Method
│
└─► System-wide architecture concerns? → Architectural Patterns
    ├─► UI/Business logic/Data separation? → MVC/MVT
    ├─► Command/Query separation? → CQRS
    ├─► Domain complexity management? → DDD
    └─► Service independence? → Microservices
```

### 1.2 Python-Specific Pattern Considerations

Python's dynamic nature changes how we implement patterns:

| Traditional OOP | Pythonic Approach |
|-----------------|-----------------|
| Strict interfaces | Duck typing + Protocols |
| Private constructors | `__new__` control + modules |
| Abstract classes | ABC + `typing.Protocol` |
| Getters/Setters | Properties + descriptors |
| Method overloading | `*args, **kwargs` + singledispatch |

---

# PART II: CREATIONAL PATTERNS
## Object Creation Mastery

---

## 2. Singleton Pattern
**Intent:** Ensure a class has only one instance and provide global access to it.

### When to Use
- ✅ Database connection pools
- ✅ Configuration managers
- ✅ Cache clients (Redis, Memcached)
- ✅ Thread pools
- ❌ Simple global variables (overkill)
- ❌ Unit testing scenarios (hard to mock)

### Implementation Comparison

```python
# singleton/implementations.py

"""
SINGLETON IMPLEMENTATIONS COMPARISON
Choose based on your threading and testing requirements
"""

import threading
from functools import wraps
from typing import Optional, Type, Dict, Any


# ─────────────────────────────────────────────────────────
# METHOD 1: Classic Thread-Safe Singleton
# Best for: Multi-threaded environments, explicit control
# Trade-off: Boilerplate code, metaclass complexity
# ─────────────────────────────────────────────────────────

class SingletonMeta(type):
    """
    Metaclass-based singleton with thread safety.
    
    Use when: You need strict instance control across threads
    """
    _instances: Dict[Type, Any] = {}
    _lock: threading.Lock = threading.Lock()
    
    def __call__(cls, *args, **kwargs):
        # Double-checked locking pattern
        if cls not in cls._instances:
            with cls._lock:
                # Second check after acquiring lock
                if cls not in cls._instances:
                    instance = super().__call__(*args, **kwargs)
                    cls._instances[cls] = instance
        return cls._instances[cls]
    
    def clear_instance(cls):
        """Utility for testing - allows resetting singleton state"""
        with cls._lock:
            cls._instances.pop(cls, None)


class DatabaseConnection(metaclass=SingletonMeta):
    """
    Production-ready database connection singleton.
    
    Features:
    - Lazy initialization
    - Thread-safe
    - Connection pooling ready
    - Test reset capability
    """
    
    def __init__(self, dsn: Optional[str] = None):
        # Only executes once due to singleton nature
        if not hasattr(self, '_initialized'):
            self.dsn = dsn or "postgresql://localhost:5432/mydb"
            self._pool = None
            self._lock = threading.RLock()
            self._initialized = True
            self._connect()
    
    def _connect(self):
        """Initialize connection pool"""
        print(f"[INIT] Creating connection pool for {self.dsn}")
        # In production: psycopg2.pool.ThreadedConnectionPool
        self._pool = {"connections": [], "max_size": 10}
    
    def get_connection(self):
        with self._lock:
            # Connection pool logic here
            return f"connection_from_{self.dsn}"
    
    def execute(self, query: str) -> list:
        conn = self.get_connection()
        print(f"[EXEC] {query} via {conn}")
        return []


# ─────────────────────────────────────────────────────────
# METHOD 2: Decorator-Based Singleton
# Best for: Simple cases, functional approach
# Trade-off: Less control over initialization parameters
# ─────────────────────────────────────────────────────────

def singleton(cls: Type) -> Type:
    """
    Singleton decorator with instance caching.
    
    Use when: You want clean syntax and don't need parameterized init
    """
    instances: Dict[Type, Any] = {}
    lock = threading.Lock()
    
    @wraps(cls)
    def wrapper(*args, **kwargs):
        if cls not in instances:
            with lock:
                if cls not in instances:
                    instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    # Attach utility methods
    wrapper.get_instance = lambda: instances.get(cls)
    wrapper.reset = lambda: instances.pop(cls, None)
    
    return wrapper


@singleton
class AppConfig:
    """
    Application configuration singleton.
    
    Usage:
        config = AppConfig()  # First call initializes
        config2 = AppConfig()  # Returns same instance
    """
    
    def __init__(self):
        self.debug = False
        self.database_url = ""
        self.secret_key = ""
        self._load_from_env()
    
    def _load_from_env(self):
        import os
        self.debug = os.getenv("DEBUG", "false").lower() == "true"
        self.database_url = os.getenv("DATABASE_URL", "")
        self.secret_key = os.getenv("SECRET_KEY", "default-secret")
    
    def reload(self):
        """Reload configuration (rarely needed with singleton)"""
        self._load_from_env()


# ─────────────────────────────────────────────────────────
# METHOD 3: Borg Pattern (Monostate)
# Best for: Shared state without identity restriction
# Trade-off: Multiple instances share state (may be confusing)
# ─────────────────────────────────────────────────────────

class BorgConfig:
    """
    All instances share the same state dictionary.
    
    Use when: You need instance methods but shared state
    Alternative to singleton when identity doesn't matter
    """
    _shared_state: Dict[str, Any] = {}
    
    def __init__(self):
        self.__dict__ = self._shared_state
        if not self._shared_state:  # First initialization
            self.settings = {}
            self.initialized = True
    
    def set(self, key: str, value: Any):
        self.settings[key] = value


# ─────────────────────────────────────────────────────────
# METHOD 4: Module-Level Singleton (Pythonic)
# Best for: Simple cases, Python convention
# Trade-off: Not a class, less structured
# ─────────────────────────────────────────────────────────

# In config_module.py:
"""
This is the most Pythonic approach - modules are singletons by nature.
Just create a module with state and import it.
"""

class _ConfigManager:
    """Private class, exposed as singleton via module"""
    
    def __init__(self):
        self._config = {}
        self._observers = []
    
    def get(self, key: str, default=None):
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any):
        old_value = self._config.get(key)
        self._config[key] = value
        self._notify(key, old_value, value)
    
    def _notify(self, key, old_val, new_val):
        for observer in self._observers:
            observer(key, old_val, new_val)
    
    def subscribe(self, callback):
        self._observers.append(callback)


# Module-level singleton instance
config = _ConfigManager()

# Usage: from config_module import config; config.set("key", "value")


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Settings as Singleton
# ─────────────────────────────────────────────────────────

from django.conf import settings
from django.core.cache import cache
import hashlib


class DjangoCacheSingleton:
    """
    Singleton backed by Django's cache framework.
    
    Use for: Distributed systems where process-level singleton isn't enough
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._init_cache()
        return cls._instance
    
    def _init_cache(self):
        self.cache_key = "singleton:instance_state"
        self.local_cache = {}
    
    def get_state(self):
        # Try local first, then distributed cache
        if not self.local_cache:
            cached = cache.get(self.cache_key)
            if cached:
                self.local_cache = cached
        return self.local_cache
    
    def set_state(self, state: dict):
        self.local_cache = state
        cache.set(self.cache_key, state, timeout=3600)


# ─────────────────────────────────────────────────────────
# TESTING UTILITIES
# ─────────────────────────────────────────────────────────

class SingletonTestHelper:
    """
    Helper to reset singletons between tests.
    Essential for test isolation.
    """
    
    @staticmethod
    def reset_all():
        """Reset all known singletons"""
        DatabaseConnection.clear_instance()
        # Reset decorator-based
        if hasattr(AppConfig, 'reset'):
            AppConfig.reset()
        # Clear Django cache
        cache.delete("singleton:instance_state")
    
    @staticmethod
    def mock_singleton(cls, mock_instance):
        """Temporarily replace singleton instance"""
        original = cls._instances.get(cls) if hasattr(cls, '_instances') else None
        cls._instances[cls] = mock_instance
        return original


# Usage Examples and Decision Guide

if __name__ == "__main__":
    print("=" * 60)
    print("SINGLETON PATTERN DEMONSTRATIONS")
    print("=" * 60)
    
    # Test 1: Metaclass Singleton
    print("\n1. Metaclass Singleton (DatabaseConnection):")
    db1 = DatabaseConnection("postgresql://prod")
    db2 = DatabaseConnection("postgresql://ignored")  # Same instance
    print(f"Same instance? {db1 is db2}")
    print(f"DSN preserved: {db2.dsn}")  # Shows first initialization value
    
    # Test 2: Decorator Singleton
    print("\n2. Decorator Singleton (AppConfig):")
    cfg1 = AppConfig()
    cfg2 = AppConfig()
    print(f"Same instance? {cfg1 is cfg2}")
    print(f"Debug mode: {cfg1.debug}")
    
    # Test 3: Borg Pattern
    print("\n3. Borg Pattern (BorgConfig):")
    b1 = BorgConfig()
    b2 = BorgConfig()
    b1.set("theme", "dark")
    print(f"Shared state? {b2.settings['theme'] == 'dark'}")
    print(f"Same identity? {b1 is b2}")  # False, but same state
```

### Django-Specific Singleton: Cache Backend

```python
# singleton/django_cache_client.py
from django.core.cache import cache
from django.conf import settings
import json
import hashlib
from typing import Any, Optional, List
import threading


class CacheClient:
    """
    Production singleton cache client with advanced features.
    
    Features:
    - Automatic namespacing
    - Version-based cache invalidation
    - Circuit breaker pattern integration
    - Metrics collection
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.namespace = getattr(settings, 'CACHE_NAMESPACE', 'app')
        self.version = getattr(settings, 'CACHE_VERSION', '1')
        self.default_timeout = getattr(settings, 'CACHE_TIMEOUT', 300)
        self._hit_count = 0
        self._miss_count = 0
        self._lock = threading.RLock()
        self._initialized = True
    
    def _make_key(self, key: str) -> str:
        """Create namespaced, versioned key"""
        namespaced = f"{self.namespace}:{self.version}:{key}"
        # Hash long keys
        if len(namespaced) > 200:
            return hashlib.md5(namespaced.encode()).hexdigest()
        return namespaced
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get with metrics tracking"""
        cache_key = self._make_key(key)
        value = cache.get(cache_key)
        
        with self._lock:
            if value is not None:
                self._hit_count += 1
                try:
                    return json.loads(value) if isinstance(value, str) else value
                except json.JSONDecodeError:
                    return value
            self._miss_count += 1
        
        return default
    
    def set(self, key: str, value: Any, timeout: Optional[int] = None) -> bool:
        """Set with automatic serialization"""
        cache_key = self._make_key(key)
        try:
            serialized = json.dumps(value) if not isinstance(value, (str, bytes)) else value
            return cache.set(cache_key, serialized, timeout or self.default_timeout)
        except (TypeError, ValueError) as e:
            # Log error, fallback to pickle or str
            cache.set(cache_key, str(value), timeout or self.default_timeout)
            return True
    
    def get_many(self, keys: List[str]) -> dict:
        """Batch get with consistent naming"""
        mapped_keys = {self._make_key(k): k for k in keys}
        cached = cache.get_many(mapped_keys.keys())
        
        results = {}
        for cache_key, original_key in mapped_keys.items():
            value = cached.get(cache_key)
            if value is not None:
                with self._lock:
                    self._hit_count += 1
                try:
                    results[original_key] = json.loads(value)
                except json.JSONDecodeError:
                    results[original_key] = value
            else:
                with self._lock:
                    self._miss_count += 1
        
        return results
    
    def delete_pattern(self, pattern: str) -> int:
        """Delete keys matching pattern (Redis-specific)"""
        # Implementation depends on cache backend
        from django_redis import get_redis_connection
        redis = get_redis_connection("default")
        pattern_key = self._make_key(pattern + "*")
        keys = redis.keys(pattern_key)
        if keys:
            return redis.delete(*keys)
        return 0
    
    def get_stats(self) -> dict:
        """Cache performance statistics"""
        total = self._hit_count + self._miss_count
        hit_rate = self._hit_count / total if total > 0 else 0
        return {
            'hits': self._hit_count,
            'misses': self._miss_count,
            'hit_rate': f"{hit_rate:.2%}",
            'namespace': self.namespace,
            'version': self.version
        }
    
    def invalidate_version(self):
        """Bump version to invalidate all existing cache"""
        with self._lock:
            self.version = str(int(self.version) + 1)
            self._hit_count = 0
            self._miss_count = 0


# Usage in Django views/models
from django.http import JsonResponse

def get_user_profile(request, user_id):
    cache_client = CacheClient()
    
    # Try cache
    profile = cache_client.get(f"user:{user_id}:profile")
    if profile:
        return JsonResponse({'cached': True, 'data': profile})
    
    # Fetch from DB
    user = User.objects.get(id=user_id)
    profile = {
        'id': user.id,
        'name': user.get_full_name(),
        'email': user.email
    }
    
    # Cache for future
    cache_client.set(f"user:{user_id}:profile", profile, timeout=600)
    return JsonResponse({'cached': False, 'data': profile})
```

---

## 3. Factory Method & Abstract Factory
**Intent:** Create objects without specifying exact classes; delegate to subclasses or families.

### Decision Matrix

| Scenario | Pattern | Implementation |
|----------|---------|----------------|
| Single product, subclass decides | Factory Method | `@classmethod create()` |
| Multiple related products | Abstract Factory | Factory class with create methods |
| Complex object with steps | Builder | Step-by-step construction |
| Object from string/config | Simple Factory | `if/elif` or registry |

### Implementation: Factory Method

```python
# factories/factory_method.py
from abc import ABC, abstractmethod
from typing import Type, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


# ─────────────────────────────────────────────────────────
# FACTORY METHOD PATTERN
# Use when: Single product type, creation varies by subclass
# ─────────────────────────────────────────────────────────

class NotificationChannel(ABC):
    """
    Product interface.
    
    Each subclass implements its own factory method for creation.
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.created_at = datetime.now()
    
    @abstractmethod
    def send(self, message: str, recipient: str) -> bool:
        pass
    
    @classmethod
    @abstractmethod
    def create(cls, config: dict) -> 'NotificationChannel':
        """
        Factory Method: Each subclass implements its own creation logic.
        """
        pass
    
    def validate_config(self) -> bool:
        """Template method - common validation"""
        return all(k in self.config for k in self.required_config_keys())
    
    @abstractmethod
    def required_config_keys(self) -> list:
        pass


class EmailChannel(NotificationChannel):
    """Concrete Product A"""
    
    def send(self, message: str, recipient: str) -> bool:
        print(f"[EMAIL] To: {recipient} | Message: {message[:50]}...")
        return True
    
    @classmethod
    def create(cls, config: dict) -> 'EmailChannel':
        """
        Factory Method implementation.
        Validates SMTP settings before creation.
        """
        instance = cls(config)
        if not instance.validate_config():
            raise ValueError("Missing SMTP configuration")
        
        # Additional setup
        instance.smtp_pool = SMTPConnectionPool(
            host=config['smtp_host'],
            port=config.get('smtp_port', 587)
        )
        return instance
    
    def required_config_keys(self) -> list:
        return ['smtp_host', 'smtp_user', 'smtp_password']


class SMSChannel(NotificationChannel):
    """Concrete Product B"""
    
    def send(self, message: str, recipient: str) -> bool:
        print(f"[SMS] To: {recipient} | Message: {message[:100]}...")
        return True
    
    @classmethod
    def create(cls, config: dict) -> 'SMSChannel':
        """Factory Method with different validation"""
        instance = cls(config)
        if not instance.validate_config():
            raise ValueError("Missing Twilio configuration")
        
        instance.twilio_client = TwilioClient(
            sid=config['twilio_sid'],
            token=config['twilio_token']
        )
        return instance
    
    def required_config_keys(self) -> list:
        return ['twilio_sid', 'twilio_token', 'from_number']


class PushChannel(NotificationChannel):
    """Concrete Product C with async setup"""
    
    def send(self, message: str, recipient: str) -> bool:
        print(f"[PUSH] To device: {recipient} | {message[:30]}...")
        return True
    
    @classmethod
    def create(cls, config: dict) -> 'PushChannel':
        instance = cls(config)
        # Async initialization
        instance.firebase_app = initialize_firebase(config['firebase_key'])
        return instance
    
    def required_config_keys(self) -> list:
        return ['firebase_key']


# ─────────────────────────────────────────────────────────
# CREATOR CLASSES (using Factory Method)
# ─────────────────────────────────────────────────────────

class NotificationService(ABC):
    """
    Creator class.
    
    Uses factory method to create channels without knowing concrete classes.
    """
    
    def __init__(self):
        self.channels: Dict[str, NotificationChannel] = {}
    
    @abstractmethod
    def create_channel(self, channel_type: str, config: dict) -> NotificationChannel:
        """
        Factory Method declaration.
        Subclasses decide which concrete channel to create.
        """
        pass
    
    def add_channel(self, name: str, channel_type: str, config: dict):
        """Use factory method to create and store channel"""
        channel = self.create_channel(channel_type, config)
        self.channels[name] = channel
        return self
    
    def notify(self, channel_name: str, message: str, recipient: str):
        channel = self.channels.get(channel_name)
        if not channel:
            raise ValueError(f"Unknown channel: {channel_name}")
        return channel.send(message, recipient)


class StandardNotificationService(NotificationService):
    """
    Concrete Creator: Standard implementation.
    
    Maps channel types to concrete classes.
    """
    
    CHANNEL_MAP = {
        'email': EmailChannel,
        'sms': SMSChannel,
        'push': PushChannel,
    }
    
    def create_channel(self, channel_type: str, config: dict) -> NotificationChannel:
        channel_class = self.CHANNEL_MAP.get(channel_type)
        if not channel_class:
            raise ValueError(f"Unknown channel type: {channel_type}")
        
        # Delegate to product's factory method
        return channel_class.create(config)


class EnterpriseNotificationService(NotificationService):
    """
    Concrete Creator: Enterprise version with additional validation.
    """
    
    def create_channel(self, channel_type: str, config: dict) -> NotificationChannel:
        # Enterprise-specific: audit logging, additional security checks
        print(f"[AUDIT] Creating {channel_type} channel")
        
        channel = StandardNotificationService().create_channel(channel_type, config)
        
        # Wrap with enterprise features
        return AuditedChannel(channel)


class AuditedChannel(NotificationChannel):
    """Decorator-like wrapper for auditing"""
    
    def __init__(self, wrapped: NotificationChannel):
        self._wrapped = wrapped
        self.config = wrapped.config
    
    def send(self, message: str, recipient: str) -> bool:
        print(f"[AUDIT] Sending notification to {recipient}")
        result = self._wrapped.send(message, recipient)
        print(f"[AUDIT] Result: {'success' if result else 'failure'}")
        return result
    
    @classmethod
    def create(cls, config: dict):
        raise NotImplementedError("Use as wrapper only")
    
    def required_config_keys(self) -> list:
        return self._wrapped.required_config_keys()


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Dynamic Channel Loading
# ─────────────────────────────────────────────────────────

from django.conf import settings


class DjangoNotificationService(NotificationService):
    """
    Django-specific creator using settings.
    """
    
    def create_channel(self, channel_type: str, config: dict = None) -> NotificationChannel:
        # Load from Django settings
        channel_config = config or settings.NOTIFICATION_CHANNELS.get(channel_type, {})
        
        # Dynamic import for extensibility
        if 'class_path' in channel_config:
            module_path, class_name = channel_config['class_path'].rsplit('.', 1)
            module = __import__(module_path, fromlist=[class_name])
            channel_class = getattr(module, class_name)
            return channel_class.create(channel_config)
        
        # Default mapping
        return StandardNotificationService().create_channel(channel_type, channel_config)


# settings.py configuration example:
"""
NOTIFICATION_CHANNELS = {
    'email': {
        'smtp_host': 'smtp.gmail.com',
        'smtp_user': 'noreply@example.com',
        'smtp_password': env('SMTP_PASSWORD'),
    },
    'sms': {
        'twilio_sid': env('TWILIO_SID'),
        'twilio_token': env('TWILIO_TOKEN'),
        'from_number': '+1234567890',
    },
    'custom': {
        'class_path': 'myapp.notifications.CustomChannel',
        'api_key': env('CUSTOM_API_KEY'),
    }
}
"""


if __name__ == "__main__":
    print("FACTORY METHOD PATTERN")
    print("=" * 50)
    
    # Create service and add channels
    service = StandardNotificationService()
    service.add_channel('primary_email', 'email', {
        'smtp_host': 'smtp.example.com',
        'smtp_user': 'user',
        'smtp_password': 'pass'
    })
    service.add_channel('marketing_sms', 'sms', {
        'twilio_sid': 'AC123',
        'twilio_token': 'token123',
        'from_number': '+1234567890'
    })
    
    # Use channels
    service.notify('primary_email', 'Welcome!', 'user@example.com')
    service.notify('marketing_sms', 'Special offer!', '+9876543210')
```

### Implementation: Abstract Factory

```python
# factories/abstract_factory.py
from abc import ABC, abstractmethod
from typing import Protocol
from dataclasses import dataclass


# ─────────────────────────────────────────────────────────
# ABSTRACT FACTORY PATTERN
# Use when: Families of related products needed together
# Example: UI toolkit (Button + Checkbox + TextField)
# ─────────────────────────────────────────────────────────

# Abstract Product Interfaces
class Button(ABC):
    @abstractmethod
    def render(self) -> str: pass
    
    @abstractmethod
    def on_click(self, handler): pass

class Checkbox(ABC):
    @abstractmethod
    def render(self) -> str: pass
    
    @abstractmethod
    def toggle(self): pass

class TextField(ABC):
    @abstractmethod
    def render(self) -> str: pass
    
    @abstractmethod
    def validate(self) -> bool: pass


# Concrete Products: Material Design Family
class MaterialButton(Button):
    def __init__(self):
        self.elevation = 2
        self.click_handler = None
    
    def render(self) -> str:
        return f'<button class="md-button" style="elevation:{self.elevation}">Click</button>'
    
    def on_click(self, handler):
        self.click_handler = handler

class MaterialCheckbox(Checkbox):
    def __init__(self):
        self.checked = False
        self.ripple = True
    
    def render(self) -> str:
        state = "checked" if self.checked else ""
        return f'<div class="md-checkbox {state}"><div class="checkmark"></div></div>'
    
    def toggle(self):
        self.checked = not self.checked

class MaterialTextField(TextField):
    def __init__(self):
        self.value = ""
        self.floating_label = True
    
    def render(self) -> str:
        return f'<div class="md-textfield"><label>Label</label><input type="text"/></div>'
    
    def validate(self) -> bool:
        return len(self.value) > 0


# Concrete Products: iOS Family
class iOSButton(Button):
    def render(self) -> str:
        return '<button class="ios-button" style="border-radius:8px">Tap</button>'
    
    def on_click(self, handler):
        pass  # iOS-specific gesture handling

class iOSCheckbox(Checkbox):
    def render(self) -> str:
        return '<div class="ios-switch"><div class="knob"></div></div>'
    
    def toggle(self):
        pass

class iOSTextField(TextField):
    def render(self) -> str:
        return '<div class="ios-textfield"><input style="border-bottom:1px solid #ccc"/></div>'
    
    def validate(self) -> bool:
        return True


# Abstract Factory Interface
class UIFactory(ABC):
    """
    Abstract Factory: Declares creation methods for each product type.
    """
    
    @abstractmethod
    def create_button(self) -> Button: pass
    
    @abstractmethod
    def create_checkbox(self) -> Checkbox: pass
    
    @abstractmethod
    def create_textfield(self) -> TextField: pass


# Concrete Factories
class MaterialUIFactory(UIFactory):
    """Creates Material Design components"""
    
    def create_button(self) -> Button:
        return MaterialButton()
    
    def create_checkbox(self) -> Checkbox:
        return MaterialCheckbox()
    
    def create_textfield(self) -> TextField:
        return MaterialTextField()

class iOSUIFactory(UIFactory):
    """Creates iOS-style components"""
    
    def create_button(self) -> Button:
        return iOSButton()
    
    def create_checkbox(self) -> Checkbox:
        return iOSCheckbox()
    
    def create_textfield(self) -> TextField:
        return iOSTextField()


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Database Backend Factory
# ─────────────────────────────────────────────────────────

from django.db import models, connection
from django.core.paginator import Paginator


class QueryExecutor(ABC):
    """Abstract product for query execution"""
    
    @abstractmethod
    def execute(self, query: str, params: dict = None): pass
    
    @abstractmethod
    def paginate(self, queryset, page_size: int): pass

class PostgreSQLExecutor(QueryExecutor):
    def execute(self, query: str, params: dict = None):
        with connection.cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()
    
    def paginate(self, queryset, page_size: int):
        # PostgreSQL-specific optimization
        return queryset.iterator(chunk_size=page_size)

class MySQLExecutor(QueryExecutor):
    def execute(self, query: str, params: dict = None):
        # MySQL-specific handling
        pass
    
    def paginate(self, queryset, page_size: int):
        return Paginator(queryset, page_size).page(1)


class CacheBackend(ABC):
    """Abstract product for caching"""
    
    @abstractmethod
    def get(self, key: str): pass
    
    @abstractmethod
    def set(self, key: str, value, timeout: int): pass

class RedisCache(CacheBackend):
    def __init__(self):
        from django_redis import get_redis_connection
        self.client = get_redis_connection("default")
    
    def get(self, key: str):
        return self.client.get(key)
    
    def set(self, key: str, value, timeout: int):
        self.client.setex(key, timeout, value)

class MemcachedCache(CacheBackend):
    def get(self, key: str):
        from django.core.cache import cache
        return cache.get(key)
    
    def set(self, key: str, value, timeout: int):
        from django.core.cache import cache
        cache.set(key, value, timeout)


class DatabaseFactory(ABC):
    """Abstract Factory for database-related products"""
    
    @abstractmethod
    def create_query_executor(self) -> QueryExecutor: pass
    
    @abstractmethod
    def create_cache_backend(self) -> CacheBackend: pass
    
    @abstractmethod
    def create_migration_engine(self): pass

class PostgreSQLFactory(DatabaseFactory):
    def create_query_executor(self) -> QueryExecutor:
        return PostgreSQLExecutor()
    
    def create_cache_backend(self) -> CacheBackend:
        return RedisCache()  # PG usually pairs with Redis
    
    def create_migration_engine(self):
        from django.db.migrations.executor import MigrationExecutor
        return MigrationExecutor(connection)

class MySQLFactory(DatabaseFactory):
    def create_query_executor(self) -> QueryExecutor:
        return MySQLExecutor()
    
    def create_cache_backend(self) -> CacheBackend:
        return MemcachedCache()  # MySQL often uses Memcached
    
    def create_migration_engine(self):
        # MySQL-specific migration handling
        pass


# Client code - works with any factory
class DataAccessLayer:
    def __init__(self, factory: DatabaseFactory):
        self.executor = factory.create_query_executor()
        self.cache = factory.create_cache_backend()
    
    def get_user_data(self, user_id: int):
        cache_key = f"user:{user_id}"
        data = self.cache.get(cache_key)
        
        if not data:
            data = self.executor.execute(
                "SELECT * FROM users WHERE id = %s", 
                {'id': user_id}
            )
            self.cache.set(cache_key, data, timeout=300)
        
        return data


# Runtime factory selection
def get_database_factory() -> DatabaseFactory:
    engine = connection.vendor  # 'postgresql', 'mysql', 'sqlite'
    
    factories = {
        'postgresql': PostgreSQLFactory,
        'mysql': MySQLFactory,
        # 'sqlite': SQLiteFactory,
    }
    
    return factories.get(engine, PostgreSQLFactory)()


# Usage
dal = DataAccessLayer(get_database_factory())
```

---

## 4. Builder Pattern
**Intent:** Separate construction of complex objects from their representation.

### When to Use vs Alternatives

| Pattern | Use When | Don't Use When |
|---------|----------|--------------|
| **Builder** | Many optional parameters, step-by-step construction, different representations | Simple objects (<4 params), no variation needed |
| **Factory** | Creation logic centralized, polymorphic products | Complex multi-step construction |
| **Prototype** | Copy existing objects, avoid subclassing | Object state is hard to extract/copy |

### Implementation: Step-by-Step Builder

```python
# builders/builder_pattern.py
from typing import Optional, List, Dict, Any, Self
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from datetime import datetime
import json


# ─────────────────────────────────────────────────────────
# PRODUCT: Complex API Request Configuration
# ─────────────────────────────────────────────────────────

@dataclass
class APIRequest:
    """
    Product: Complex object with many optional parameters.
    
    Without Builder: Constructor would have 10+ parameters
    """
    # Required
    url: str
    method: str = "GET"
    
    # Optional with defaults
    headers: Dict[str, str] = field(default_factory=dict)
    query_params: Dict[str, Any] = field(default_factory=dict)
    body: Optional[dict] = None
    timeout: int = 30
    retries: int = 3
    retry_delay: float = 1.0
    auth: Optional[Dict] = None
    hooks: List[callable] = field(default_factory=list)
    middleware: List[Any] = field(default_factory=list)
    cache_policy: Optional[str] = None
    log_level: str = "INFO"
    
    # Internal state
    created_at: datetime = field(default_factory=datetime.now)
    request_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    
    def to_curl(self) -> str:
        """Convert to curl command for debugging"""
        parts = [f"curl -X {self.method}"]
        for k, v in self.headers.items():
            parts.append(f'-H "{k}: {v}"')
        if self.body:
            parts.append(f"-d '{json.dumps(self.body)}'")
        parts.append(f'"{self.url}"')
        return " \\\n  ".join(parts)


# ─────────────────────────────────────────────────────────
# BUILDER INTERFACE & CONCRETE BUILDERS
# ─────────────────────────────────────────────────────────

class RequestBuilder(ABC):
    """
    Abstract Builder: Declares construction steps.
    """
    
    @abstractmethod
    def set_url(self, url: str) -> Self: pass
    
    @abstractmethod
    def set_method(self, method: str) -> Self: pass
    
    @abstractmethod
    def add_header(self, key: str, value: str) -> Self: pass
    
    @abstractmethod
    def set_auth_token(self, token: str) -> Self: pass
    
    @abstractmethod
    def set_body(self, body: dict) -> Self: pass
    
    @abstractmethod
    def set_timeout(self, seconds: int) -> Self: pass
    
    @abstractmethod
    def build(self) -> APIRequest: pass


class HTTPRequestBuilder(RequestBuilder):
    """
    Concrete Builder: Implements construction logic.
    
    Features:
    - Fluent interface (method chaining)
    - Validation at build time
    - Sensible defaults
    """
    
    def __init__(self):
        self._reset()
    
    def _reset(self):
        """Initialize/reset builder state"""
        self._url = ""
        self._method = "GET"
        self._headers: Dict[str, str] = {}
        self._query_params: Dict[str, Any] = {}
        self._body: Optional[dict] = None
        self._timeout = 30
        self._retries = 3
        self._auth: Optional[Dict] = None
        self._hooks: List[callable] = []
        return self
    
    def set_url(self, url: str) -> Self:
        self._url = url
        return self
    
    def set_method(self, method: str) -> Self:
        self._method = method.upper()
        return self
    
    def add_header(self, key: str, value: str) -> Self:
        self._headers[key] = value
        return self
    
    def add_query_param(self, key: str, value: Any) -> Self:
        self._query_params[key] = value
        return self
    
    def set_auth_token(self, token: str) -> Self:
        self._auth = {"type": "bearer", "token": token}
        self._headers["Authorization"] = f"Bearer {token}"
        return self
    
    def set_auth_basic(self, username: str, password: str) -> Self:
        import base64
        credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
        self._headers["Authorization"] = f"Basic {credentials}"
        return self
    
    def set_body(self, body: dict) -> Self:
        self._body = body
        if body:
            self._headers.setdefault("Content-Type", "application/json")
        return self
    
    def set_timeout(self, seconds: int) -> Self:
        self._timeout = max(1, seconds)
        return self
    
    def set_retries(self, count: int, delay: float = 1.0) -> Self:
        self._retries = count
        self._retry_delay = delay
        return self
    
    def add_hook(self, hook: callable) -> Self:
        self._hooks.append(hook)
        return self
    
    def build(self) -> APIRequest:
        """
        Build and validate the product.
        
        Validation ensures object is always in valid state.
        """
        if not self._url:
            raise ValueError("URL is required")
        
        # Construct full URL with query params
        full_url = self._url
        if self._query_params:
            from urllib.parse import urlencode
            full_url += "?" + urlencode(self._query_params)
        
        request = APIRequest(
            url=full_url,
            method=self._method,
            headers=self._headers.copy(),
            query_params=self._query_params.copy(),
            body=self._body,
            timeout=self._timeout,
            retries=self._retries,
            auth=self._auth,
            hooks=self._hooks.copy()
        )
        
        # Reset for next use (optional pattern)
        # self._reset()
        
        return request


# ─────────────────────────────────────────────────────────
# SPECIALIZED BUILDERS (Director Pattern)
# ─────────────────────────────────────────────────────────

class RequestDirector:
    """
    Director: Predefined construction recipes.
    
    Knows which steps to call to build common configurations.
    """
    
    def __init__(self, builder: RequestBuilder):
        self._builder = builder
    
    def build_get_request(self, endpoint: str, token: str) -> APIRequest:
        """Recipe: Simple authenticated GET"""
        return (self._builder
                .set_url(endpoint)
                .set_method("GET")
                .set_auth_token(token)
                .add_header("Accept", "application/json")
                .build())
    
    def build_post_request(self, endpoint: str, data: dict, token: str) -> APIRequest:
        """Recipe: POST with JSON body"""
        return (self._builder
                .set_url(endpoint)
                .set_method("POST")
                .set_auth_token(token)
                .set_body(data)
                .add_header("Accept", "application/json")
                .build())
    
    def build_file_upload(self, endpoint: str, file_path: str, token: str) -> APIRequest:
        """Recipe: Multipart file upload"""
        return (self._builder
                .set_url(endpoint)
                .set_method("POST")
                .set_auth_token(token)
                .add_header("Content-Type", "multipart/form-data")
                # .set_file(file_path)  # Would add file handling
                .build())
    
    def build_paginated_request(self, endpoint: str, page: int, token: str) -> APIRequest:
        """Recipe: API request with pagination"""
        return (self._builder
                .set_url(endpoint)
                .set_method("GET")
                .set_auth_token(token)
                .add_query_param("page", page)
                .add_query_param("limit", 20)
                .build())


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Model Builder
# ─────────────────────────────────────────────────────────

from django.db import models, transaction
from django.contrib.auth.models import User


class UserProfileBuilder:
    """
    Builder for complex Django model creation.
    
    Handles:
    - Multi-table inheritance
    - Related object creation
    - Validation
    - Signals suppression
    """
    
    def __init__(self):
        self._username: Optional[str] = None
        self._email: Optional[str] = None
        self._password: Optional[str] = None
        self._first_name: str = ""
        self._last_name: str = ""
        self._is_staff: bool = False
        self._profile_data: Dict = {}
        self._groups: List[str] = []
        self._permissions: List[str] = []
        self._send_welcome_email: bool = True
        self._skip_signals: bool = False
    
    def set_credentials(self, username: str, email: str, password: str) -> Self:
        self._username = username
        self._email = email
        self._password = password
        return self
    
    def set_name(self, first: str, last: str) -> Self:
        self._first_name = first
        self._last_name = last
        return self
    
    def set_staff_status(self, is_staff: bool) -> Self:
        self._is_staff = is_staff
        return self
    
    def add_profile_field(self, key: str, value: Any) -> Self:
        self._profile_data[key] = value
        return self
    
    def add_group(self, group_name: str) -> Self:
        self._groups.append(group_name)
        return self
    
    def suppress_signals(self) -> Self:
        """Prevent post_save signals during creation"""
        self._skip_signals = True
        return self
    
    @transaction.atomic
    def build(self) -> User:
        """Atomic creation of user with all related data"""
        if not all([self._username, self._email, self._password]):
            raise ValueError("Username, email, and password are required")
        
        # Create user
        user = User.objects.create_user(
            username=self._username,
            email=self._email,
            password=self._password,
            first_name=self._first_name,
            last_name=self._last_name,
            is_staff=self._is_staff
        )
        
        # Create profile
        if self._profile_data:
            UserProfile.objects.create(
                user=user,
                **self._profile_data
            )
        
        # Add groups
        for group_name in self._groups:
            group, _ = Group.objects.get_or_create(name=group_name)
            user.groups.add(group)
        
        # Send welcome email (unless suppressed)
        if self._send_welcome_email and not self._skip_signals:
            from django.core.mail import send_mail
            send_mail(
                'Welcome!',
                'Thanks for joining.',
                'from@example.com',
                [self._email]
            )
        
        return user


# Usage comparison
if __name__ == "__main__":
    print("BUILDER PATTERN DEMONSTRATIONS")
    print("=" * 60)
    
    # Without builder (messy):
    # request = APIRequest(url="...", method="POST", headers={...}, body={...}, ...)
    
    # With builder (clean, readable):
    builder = HTTPRequestBuilder()
    request = (builder
        .set_url("https://api.example.com/users")
        .set_method("POST")
        .set_auth_token("abc123")
        .set_body({"name": "John", "email": "john@example.com"})
        .set_timeout(10)
        .set_retries(3, delay=2.0)
        .add_header("X-Request-ID", "unique-id-123")
        .build())
    
    print(f"Request ID: {request.request_id}")
    print(f"Method: {request.method}")
    print(f"Curl command:\n{request.to_curl()}")
    
    # Using Director
    print("\n--- Using Director ---")
    director = RequestDirector(HTTPRequestBuilder())
    get_req = director.build_get_request(
        "https://api.example.com/items",
        token="my-token"
    )
    print(f"Director GET: {get_req.url}")
```

### Advanced Builder: SQL Query Builder

```python
# builders/sql_builder.py
from typing import List, Dict, Any, Optional, Union, Self
from dataclasses import dataclass
from enum import Enum, auto


class Operator(Enum):
    EQ = "="
    NE = "!="
    GT = ">"
    GTE = ">="
    LT = "<"
    LTE = "<="
    LIKE = "LIKE"
    IN = "IN"
    BETWEEN = "BETWEEN"
    IS_NULL = "IS NULL"


@dataclass
class Condition:
    column: str
    operator: Operator
    value: Any
    logical: str = "AND"  # AND or OR


class QueryBuilder:
    """
    SQL Query Builder with validation and parameterization.
    
    Prevents SQL injection, handles complex WHERE clauses,
    supports JOINs, aggregations, and subqueries.
    """
    
    def __init__(self):
        self._select: List[str] = ["*"]
        self._from: Optional[str] = None
        self._joins: List[Dict] = []
        self._where: List[Condition] = []
        self._group_by: List[str] = []
        self._having: List[Condition] = []
        self._order_by: List[tuple] = []  # (column, direction)
        self._limit: Optional[int] = None
        self._offset: Optional[int] = None
        self._params: List[Any] = []
        self._for_update: bool = False
    
    def select(self, *columns: str) -> Self:
        self._select = list(columns) if columns else ["*"]
        return self
    
    def from_table(self, table: str) -> Self:
        self._from = table
        return self
    
    def join(self, table: str, on: str, join_type: str = "INNER") -> Self:
        self._joins.append({
            'type': join_type,
            'table': table,
            'on': on
        })
        return self
    
    def left_join(self, table: str, on: str) -> Self:
        return self.join(table, on, "LEFT")
    
    def where(self, column: str, operator: Union[Operator, str], value: Any) -> Self:
        op = operator if isinstance(operator, Operator) else Operator(operator)
        self._where.append(Condition(column, op, value, "AND"))
        return self
    
    def or_where(self, column: str, operator: Union[Operator, str], value: Any) -> Self:
        op = operator if isinstance(operator, Operator) else Operator(operator)
        self._where.append(Condition(column, op, value, "OR"))
        return self
    
    def where_in(self, column: str, values: List[Any]) -> Self:
        self._where.append(Condition(column, Operator.IN, values, "AND"))
        return self
    
    def where_null(self, column: str) -> Self:
        self._where.append(Condition(column, Operator.IS_NULL, None, "AND"))
        return self
    
    def group_by(self, *columns: str) -> Self:
        self._group_by.extend(columns)
        return self
    
    def order_by(self, column: str, direction: str = "ASC") -> Self:
        self._order_by.append((column, direction.upper()))
        return self
    
    def limit(self, count: int) -> Self:
        self._limit = max(0, count)
        return self
    
    def offset(self, count: int) -> Self:
        self._offset = max(0, count)
        return self
    
    def for_update(self) -> Self:
        self._for_update = True
        return self
    
    def _build_where(self) -> str:
        """Build WHERE clause with proper parameterization"""
        if not self._where:
            return ""
        
        clauses = []
        for i, condition in enumerate(self._where):
            prefix = f" {condition.logical} " if i > 0 else ""
            
            if condition.operator == Operator.IS_NULL:
                clauses.append(f"{prefix}{condition.column} IS NULL")
            elif condition.operator == Operator.IN:
                placeholders = ", ".join(["%s"] * len(condition.value))
                clauses.append(f"{prefix}{condition.column} IN ({placeholders})")
                self._params.extend(condition.value)
            elif condition.operator == Operator.BETWEEN:
                clauses.append(f"{prefix}{condition.column} BETWEEN %s AND %s")
                self._params.extend(condition.value)
            else:
                clauses.append(f"{prefix}{condition.column} {condition.operator.value} %s")
                self._params.append(condition.value)
        
        return "WHERE " + "".join(clauses)
    
    def build(self) -> tuple:
        """
        Build SQL string and parameters.
        
        Returns: (sql_string, parameters_tuple)
        """
        if not self._from:
            raise ValueError("FROM table is required")
        
        parts = [f"SELECT {', '.join(self._select)}"]
        parts.append(f"FROM {self._from}")
        
        for join in self._joins:
            parts.append(f"{join['type']} JOIN {join['table']} ON {join['on']}")
        
        where_clause = self._build_where()
        if where_clause:
            parts.append(where_clause)
        
        if self._group_by:
            parts.append(f"GROUP BY {', '.join(self._group_by)}")
        
        if self._order_by:
            order_clauses = [f"{col} {dir}" for col, dir in self._order_by]
            parts.append(f"ORDER BY {', '.join(order_clauses)}")
        
        if self._limit is not None:
            parts.append(f"LIMIT {self._limit}")
        
        if self._offset is not None:
            parts.append(f"OFFSET {self._offset}")
        
        if self._for_update:
            parts.append("FOR UPDATE")
        
        sql = " ".join(parts)
        return sql, tuple(self._params)
    
    def clone(self) -> 'QueryBuilder':
        """Create copy for subqueries or variations"""
        new_builder = QueryBuilder()
        new_builder._select = self._select.copy()
        new_builder._from = self._from
        new_builder._joins = self._joins.copy()
        new_builder._where = self._where.copy()
        new_builder._group_by = self._group_by.copy()
        new_builder._having = self._having.copy()
        new_builder._order_by = self._order_by.copy()
        new_builder._limit = self._limit
        new_builder._offset = self._offset
        return new_builder


# Django integration
from django.db import connection

class DjangoQueryExecutor:
    """Execute QueryBuilder results in Django"""
    
    @staticmethod
    def execute(builder: QueryBuilder):
        sql, params = builder.build()
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    
    @staticmethod
    def execute_to_dict(builder: QueryBuilder) -> List[Dict]:
        sql, params = builder.build()
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            columns = [col[0] for col in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]


# Usage
if __name__ == "__main__":
    builder = (QueryBuilder()
        .select("id", "name", "email")
        .from_table("users")
        .left_join("profiles", "users.id = profiles.user_id")
        .where("active", Operator.EQ, True)
        .where("age", Operator.GTE, 18)
        .or_where("role", Operator.EQ, "admin")
        .order_by("created_at", "DESC")
        .limit(10))
    
    sql, params = builder.build()
    print(f"SQL: {sql}")
    print(f"Params: {params}")
```

---

# PART III: STRUCTURAL PATTERNS
## Building Flexible Relationships

---

## 5. Adapter Pattern
**Intent:** Convert one interface to another; allow incompatible interfaces to work together.

### Adapter Decision Matrix

| Situation | Adapter Type | Implementation |
|-----------|-------------|----------------|
| Different method names | Object Adapter | Composition |
| Need to adapt class and subclasses | Class Adapter | Inheritance (rare in Python) |
| Multiple adaptations needed | Two-way Adapter | Bidirectional mapping |
| Adapting to multiple interfaces | Facade + Adapter | Combined pattern |

### Implementation: Multi-Layer Adapter System

```python
# adapters/adapter_system.py
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
import json
from datetime import datetime


# ─────────────────────────────────────────────────────────
# TARGET INTERFACES (What our application expects)
# ─────────────────────────────────────────────────────────

class PaymentProcessor(ABC):
    """Target interface for all payment operations"""
    
    @abstractmethod
    def charge(self, amount: float, currency: str, card_token: str) -> Dict:
        """Process a charge and return standardized response"""
        pass
    
    @abstractmethod
    def refund(self, transaction_id: str, amount: Optional[float] = None) -> Dict:
        """Refund a transaction"""
        pass
    
    @abstractmethod
    def get_transaction(self, transaction_id: str) -> Dict:
        """Retrieve transaction details"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Processor identifier"""
        pass


class NotificationService(ABC):
    """Target interface for notifications"""
    
    @abstractmethod
    def send(self, recipient: str, message: str, **options) -> str:
        """Send notification, return message ID"""
        pass
    
    @abstractmethod
    def get_status(self, message_id: str) -> str:
        """Check delivery status"""
        pass


# ─────────────────────────────────────────────────────────
# ADAPTEES (Third-party libraries with incompatible interfaces)
# ─────────────────────────────────────────────────────────

class StripeSDK:
    """
    Adaptee: Stripe's actual Python SDK (simplified).
    
    Methods don't match our PaymentProcessor interface.
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self._client = {"api_key": api_key}  # Simulated client
    
    def create_charge(self, params: dict) -> dict:
        """Stripe's native method"""
        print(f"[Stripe SDK] Charging ${params['amount']/100} {params['currency']}")
        return {
            'id': 'ch_' + 'x' * 24,
            'amount': params['amount'],
            'currency': params['currency'],
            'status': 'succeeded',
            'created': int(datetime.now().timestamp())
        }
    
    def create_refund(self, charge_id: str, amount: int = None) -> dict:
        print(f"[Stripe SDK] Refunding charge {charge_id}")
        return {
            'id': 're_' + 'x' * 24,
            'charge': charge_id,
            'amount': amount,
            'status': 'succeeded'
        }
    
    def retrieve_charge(self, charge_id: str) -> dict:
        return {
            'id': charge_id,
            'amount': 5000,
            'status': 'succeeded'
        }


class PayPalSDK:
    """
    Adaptee: PayPal's SDK with completely different interface.
    """
    
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
    
    def authenticate(self) -> str:
        """PayPal requires separate authentication step"""
        self.access_token = "paypal_token_" + "x" * 20
        return self.access_token
    
    def doDirectPayment(self, payment_details: dict) -> str:
        """PayPal's method name and structure differ"""
        print(f"[PayPal SDK] Processing ${payment_details['AMT']}")
        # Returns JSON string, not dict
        return json.dumps({
            'TRANSACTIONID': 'PAY-' + 'X' * 17,
            'AMT': payment_details['AMT'],
            'CURRENCYCODE': payment_details['CURRENCYCODE'],
            'PAYMENTSTATUS': 'Completed',
            'TIMESTAMP': datetime.now().isoformat()
        })
    
    def doVoid(self, transaction_id: str) -> str:
        return json.dumps({
            'REFUNDTRANSACTIONID': 'REF-' + 'X' * 15,
            'GROSSREFUNDAMT': '10.00'
        })


class TwilioSDK:
    """Adaptee: Twilio for SMS"""
    
    def __init__(self, account_sid: str, auth_token: str):
        self.account_sid = account_sid
        self.auth_token = auth_token
    
    def messages_create(self, to: str, from_: str, body: str) -> Any:
        """Twilio's method signature"""
        print(f"[Twilio] SMS to {to}: {body[:30]}...")
        # Returns complex object, not dict
        class Message:
            def __init__(self):
                self.sid = 'SM' + 'x' * 32
                self.status = 'queued'
                self.date_sent = None
        return Message()
    
    def fetch_message(self, sid: str) -> Any:
        class Message:
            def __init__(self):
                self.sid = sid
                self.status = 'delivered'
        return Message()


# ─────────────────────────────────────────────────────────
# OBJECT ADAPTERS (Composition-based)
# Preferred in Python - flexible, works with any subclass
# ─────────────────────────────────────────────────────────

class StripeAdapter(PaymentProcessor):
    """
    Object Adapter: Wraps StripeSDK to match PaymentProcessor interface.
    
    Responsibilities:
    - Convert method names (charge -> create_charge)
    - Transform parameters (dollars -> cents)
    - Normalize responses (Stripe format -> standard format)
    - Handle Stripe-specific errors
    """
    
    def __init__(self, api_key: str):
        self._stripe = StripeSDK(api_key)
        self._name = "stripe"
    
    @property
    def name(self) -> str:
        return self._name
    
    def charge(self, amount: float, currency: str, card_token: str) -> Dict:
        """Adapt Stripe's create_charge to our interface"""
        try:
            # Transform parameters
            stripe_params = {
                'amount': int(amount * 100),  # Convert to cents
                'currency': currency.lower(),
                'source': card_token,
            }
            
            # Call adaptee
            result = self._stripe.create_charge(stripe_params)
            
            # Transform response to standard format
            return {
                'success': True,
                'transaction_id': result['id'],
                'amount': result['amount'] / 100,  # Back to dollars
                'currency': result['currency'].upper(),
                'status': self._map_status(result['status']),
                'processor': self.name,
                'raw_response': result,
                'timestamp': datetime.fromtimestamp(result['created'])
            }
        except Exception as e:
            return self._handle_error(e)
    
    def refund(self, transaction_id: str, amount: Optional[float] = None) -> Dict:
        try:
            # Stripe expects cents
            amount_cents = int(amount * 100) if amount else None
            
            result = self._stripe.create_refund(transaction_id, amount_cents)
            
            return {
                'success': True,
                'refund_id': result['id'],
                'transaction_id': result['charge'],
                'amount': (result['amount'] / 100) if result['amount'] else None,
                'status': 'refunded',
                'processor': self.name
            }
        except Exception as e:
            return self._handle_error(e)
    
    def get_transaction(self, transaction_id: str) -> Dict:
        result = self._stripe.retrieve_charge(transaction_id)
        return {
            'transaction_id': result['id'],
            'amount': result['amount'] / 100,
            'status': self._map_status(result['status']),
            'processor': self.name
        }
    
    def _map_status(self, stripe_status: str) -> str:
        """Map Stripe-specific statuses to standard statuses"""
        mapping = {
            'succeeded': 'completed',
            'pending': 'pending',
            'failed': 'failed',
            'canceled': 'cancelled',
        }
        return mapping.get(stripe_status, 'unknown')
    
    def _handle_error(self, error: Exception) -> Dict:
        """Standardize error format"""
        return {
            'success': False,
            'error': str(error),
            'error_code': getattr(error, 'code', 'unknown'),
            'processor': self.name
        }


class PayPalAdapter(PaymentProcessor):
    """
    Adapter for PayPal with more complex transformations.
    
    Handles:
    - Separate authentication step
    - JSON string responses (not dicts)
    - Different parameter naming (AMT vs amount)
    """
    
    def __init__(self, client_id: str, client_secret: str):
        self._paypal = PayPalSDK(client_id, client_secret)
        self._name = "paypal"
        self._authenticate()
    
    def _authenticate(self):
        """Handle PayPal's auth requirement"""
        self._paypal.authenticate()
    
    @property
    def name(self) -> str:
        return self._name
    
    def charge(self, amount: float, currency: str, card_token: str) -> Dict:
        # PayPal uses different parameter structure
        payment_details = {
            'AMT': f"{amount:.2f}",  # String with 2 decimals
            'CURRENCYCODE': currency.upper(),  # Uppercase
            'CREDITCARD': card_token,  # Different param name
            'PAYMENTACTION': 'Sale'
        }
        
        # Returns JSON string - parse it
        json_result = self._paypal.doDirectPayment(payment_details)
        result = json.loads(json_result)
        
        return {
            'success': result['PAYMENTSTATUS'] == 'Completed',
            'transaction_id': result['TRANSACTIONID'],
            'amount': float(result['AMT']),
            'currency': result['CURRENCYCODE'],
            'status': 'completed' if result['PAYMENTSTATUS'] == 'Completed' else 'failed',
            'processor': self.name,
            'raw_response': result,
            'timestamp': datetime.fromisoformat(result['TIMESTAMP'])
        }
    
    def refund(self, transaction_id: str, amount: Optional[float] = None) -> Dict:
        json_result = self._paypal.doVoid(transaction_id)
        result = json.loads(json_result)
        
        return {
            'success': True,
            'refund_id': result['REFUNDTRANSACTIONID'],
            'transaction_id': transaction_id,
            'amount': float(result.get('GROSSREFUNDAMT', 0)),
            'status': 'refunded',
            'processor': self.name
        }
    
    def get_transaction(self, transaction_id: str) -> Dict:
        # PayPal doesn't have direct equivalent - simulate or raise
        raise NotImplementedError("PayPal requires different approach for transaction lookup")


class TwilioAdapter(NotificationService):
    """Adapter for Twilio SMS"""
    
    def __init__(self, account_sid: str, auth_token: str, from_number: str):
        self._twilio = TwilioSDK(account_sid, auth_token)
        self._from = from_number
    
    def send(self, recipient: str, message: str, **options) -> str:
        # Twilio expects 'from_' not 'from' (Python keyword)
        result = self._twilio.messages_create(
            to=recipient,
            from_=self._from,
            body=message
        )
        return result.sid  # Extract ID from object
    
    def get_status(self, message_id: str) -> str:
        result = self._twilio.fetch_message(message_id)
        return result.status


# ─────────────────────────────────────────────────────────
# TWO-WAY ADAPTER (Bidirectional)
# Useful when both interfaces need to be supported
# ─────────────────────────────────────────────────────────

class TwoWayPaymentAdapter:
    """
    Two-way adapter: Can be used as PaymentProcessor OR native SDK.
    
    Use case: Gradual migration where some code uses old interface,
    some uses new.
    """
    
    def __init__(self, processor: PaymentProcessor):
        self._processor = processor
    
    # PaymentProcessor interface
    def charge(self, amount: float, currency: str, card_token: str):
        return self._processor.charge(amount, currency, card_token)
    
    def refund(self, transaction_id: str, amount: Optional[float] = None):
        return self._processor.refund(transaction_id, amount)
    
    # Native SDK interface (for backward compatibility)
    def create_charge(self, params: dict):
        """Expose as Stripe-style for legacy code"""
        return self.charge(
            amount=params['amount'] / 100,
            currency=params['currency'],
            card_token=params.get('source', '')
        )
    
    def create_refund(self, charge_id: str, amount: int = None):
        return self.refund(
            transaction_id=charge_id,
            amount=amount / 100 if amount else None
        )


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Payment Gateway Service
# ─────────────────────────────────────────────────────────

from django.conf import settings


class PaymentGatewayService:
    """
    Django service using adapters for multiple payment processors.
    
    Features:
    - Automatic processor selection
    - Fallback between processors
    - Unified logging
    """
    
    def __init__(self):
        self._adapters: Dict[str, PaymentProcessor] = {}
        self._load_adapters()
    
    def _load_adapters(self):
        """Initialize adapters from Django settings"""
        gateway_config = getattr(settings, 'PAYMENT_GATEWAYS', {})
        
        if 'stripe' in gateway_config:
            self._adapters['stripe'] = StripeAdapter(
                gateway_config['stripe']['api_key']
            )
        
        if 'paypal' in gateway_config:
            self._adapters['paypal'] = PayPalAdapter(
                gateway_config['paypal']['client_id'],
                gateway_config['paypal']['client_secret']
            )
    
    def process_payment(self, amount: float, currency: str = "USD", 
                       processor: str = None, **kwargs) -> Dict:
        """
        Process payment using specified or default processor.
        
        Adapter pattern allows treating all processors uniformly.
        """
        if not processor:
            processor = getattr(settings, 'DEFAULT_PAYMENT_PROCESSOR', 'stripe')
        
        adapter = self._adapters.get(processor)
        if not adapter:
            raise ValueError(f"Unknown payment processor: {processor}")
        
        # All adapters implement same interface - no special handling needed
        result = adapter.charge(amount, currency, kwargs.get('card_token'))
        
        # Log through Django
        from django.db import connection
        PaymentLog.objects.create(
            processor=adapter.name,
            amount=amount,
            transaction_id=result.get('transaction_id'),
            status=result['status'],
            raw_response=result.get('raw_response')
        )
        
        return result
    
    def refund_payment(self, transaction_id: str, processor: str, 
                       amount: float = None) -> Dict:
        """Refund using appropriate adapter"""
        adapter = self._adapters[processor]
        return adapter.refund(transaction_id, amount)


# Django model for logging
from django.db import models

class PaymentLog(models.Model):
    processor = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, db_index=True)
    status = models.CharField(max_length=20)
    raw_response = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)


# Usage
if __name__ == "__main__":
    print("ADAPTER PATTERN DEMONSTRATIONS")
    print("=" * 60)
    
    # Stripe through adapter
    stripe = StripeAdapter("sk_test_xxx")
    result = stripe.charge(99.99, "USD", "tok_visa")
    print(f"Stripe result: {result['status']} (ID: {result['transaction_id']})")
    
    # PayPal through adapter - same interface!
    paypal = PayPalAdapter("client_id", "client_secret")
    result = paypal.charge(49.99, "EUR", "card_token")
    print(f"PayPal result: {result['status']} (ID: {result['transaction_id']})")
```

---

## 6. Decorator Pattern
**Intent:** Add responsibilities to objects dynamically without affecting other objects.

### Decorator vs Inheritance vs Mixins

| Approach | Use When | Python Implementation |
|----------|----------|---------------------|
| **Inheritance** | "Is-a" relationship, static extension | `class Child(Parent)` |
| **Mixin** | Shared functionality across unrelated classes | `class MyClass(Mixin1, Mixin2)` |
| **Decorator** | "Has-a" capability, dynamic addition, stacking | Wrapper classes or `@decorator` |

### Implementation: Class-based Decorators

```python
# decorators/class_decorators.py
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
import functools


# ─────────────────────────────────────────────────────────
# COMPONENT INTERFACE
# ─────────────────────────────────────────────────────────

class Coffee(ABC):
    """Component: Base interface for all coffee types"""
    
    @abstractmethod
    def cost(self) -> float:
        pass
    
    @abstractmethod
    def description(self) -> str:
        pass
    
    @abstractmethod
    def ingredients(self) -> List[str]:
        pass


# ─────────────────────────────────────────────────────────
# CONCRETE COMPONENTS
# ─────────────────────────────────────────────────────────

class SimpleCoffee(Coffee):
    """Concrete Component: Basic coffee"""
    
    def cost(self) -> float:
        return 2.0
    
    def description(self) -> str:
        return "Simple coffee"
    
    def ingredients(self) -> List[str]:
        return ["coffee", "water"]


class PremiumCoffee(Coffee):
    """Concrete Component: Premium base"""
    
    def cost(self) -> float:
        return 4.0
    
    def description(self) -> str:
        return "Premium single-origin coffee"
    
    def ingredients(self) -> List[str]:
        return ["premium beans", "filtered water"]


# ─────────────────────────────────────────────────────────
# DECORATOR BASE CLASS
# Maintains same interface as Component
# ─────────────────────────────────────────────────────────

class CoffeeDecorator(Coffee):
    """
    Base Decorator: Maintains reference to wrapped component.
    
    All concrete decorators inherit from this.
    """
    
    def __init__(self, coffee: Coffee):
        self._wrapped = coffee
    
    def cost(self) -> float:
        # Delegate to wrapped component
        return self._wrapped.cost()
    
    def description(self) -> str:
        return self._wrapped.description()
    
    def ingredients(self) -> List[str]:
        return self._wrapped.ingredients()


# ─────────────────────────────────────────────────────────
# CONCRETE DECORATORS
# Add specific responsibilities
# ─────────────────────────────────────────────────────────

class MilkDecorator(CoffeeDecorator):
    """Adds milk to coffee"""
    
    def __init__(self, coffee: Coffee, milk_type: str = "whole"):
        super().__init__(coffee)
        self.milk_type = milk_type
        self._cost = 0.5
    
    def cost(self) -> float:
        return super().cost() + self._cost
    
    def description(self) -> str:
        return f"{super().description()}, {self.milk_type} milk"
    
    def ingredients(self) -> List[str]:
        return super().ingredients() + [f"{self.milk_type} milk"]


class SugarDecorator(CoffeeDecorator):
    """Adds sugar to coffee"""
    
    def __init__(self, coffee: Coffee, packets: int = 1):
        super().__init__(coffee)
        self.packets = packets
        self._cost_per_packet = 0.1
    
    def cost(self) -> float:
        return super().cost() + (self.packets * self._cost_per_packet)
    
    def description(self) -> str:
        return f"{super().description()}, {self.packets} sugar"
    
    def ingredients(self) -> List[str]:
        return super().ingredients() + [f"sugar x{self.packets}"]


class WhipDecorator(CoffeeDecorator):
    """Adds whipped cream"""
    
    def cost(self) -> float:
        return super().cost() + 0.7
    
    def description(self) -> str:
        return f"{super().description()}, whipped cream"
    
    def ingredients(self) -> List[str]:
        return super().ingredients() + ["whipped cream"]


class FlavorDecorator(CoffeeDecorator):
    """Adds flavored syrup"""
    
    SYRUP_COSTS = {
        'vanilla': 0.6,
        'caramel': 0.7,
        'hazelnut': 0.8,
        'peppermint': 0.6
    }
    
    def __init__(self, coffee: Coffee, flavor: str):
        super().__init__(coffee)
        self.flavor = flavor
        self._cost = self.SYRUP_COSTS.get(flavor, 0.5)
    
    def cost(self) -> float:
        return super().cost() + self._cost
    
    def description(self) -> str:
        return f"{super().description()}, {self.flavor} syrup"
    
    def ingredients(self) -> List[str]:
        return super().ingredients() + [f"{self.flavor} syrup"]


# ─────────────────────────────────────────────────────────
# ADVANCED DECORATOR: Caching with Metadata
# ─────────────────────────────────────────────────────────

class CachedCoffeeDecorator(CoffeeDecorator):
    """
    Smart decorator that caches calculations and tracks access.
    
    Demonstrates decorators can add behavior beyond simple wrapping.
    """
    
    def __init__(self, coffee: Coffee):
        super().__init__(coffee)
        self._cost_cache: Optional[float] = None
        self._access_count = 0
        self._last_accessed: Optional[datetime] = None
    
    def cost(self) -> float:
        self._track_access()
        if self._cost_cache is None:
            self._cost_cache = super().cost()
        return self._cost_cache
    
    def description(self) -> str:
        self._track_access()
        return super().description()
    
    def _track_access(self):
        self._access_count += 1
        self._last_accessed = datetime.now()
    
    def get_stats(self) -> Dict:
        return {
            'access_count': self._access_count,
            'last_accessed': self._last_accessed,
            'cached_cost': self._cost_cache
        }
    
    def invalidate_cache(self):
        """Manual cache control"""
        self._cost_cache = None


# ─────────────────────────────────────────────────────────
# FUNCTIONAL DECORATORS (Pythonic Approach)
# Using functions and closures
# ─────────────────────────────────────────────────────────

def audit_decorator(func):
    """
    Function decorator for auditing method calls.
    Can be applied to any Coffee method.
    """
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        result = func(self, *args, **kwargs)
        if hasattr(self, '_audit_log'):
            self._audit_log.append({
                'method': func.__name__,
                'result': result,
                'timestamp': datetime.now()
            })
        return result
    return wrapper


def timing_decorator(func):
    """Decorator to measure execution time"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = datetime.now()
        result = func(*args, **kwargs)
        elapsed = (datetime.now() - start).total_seconds()
        print(f"[TIMING] {func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: View Decorators
# ─────────────────────────────────────────────────────────

from django.http import HttpResponse, JsonResponse
from django.views import View
from django.core.cache import cache
from django.contrib.auth.decorators import login_required
import json


class ViewDecorator:
    """
    Class-based decorator for Django views.
    
    Allows composition of view behaviors without inheritance hell.
    """
    
    def __init__(self, view):
        self._view = view
    
    def dispatch(self, request, *args, **kwargs):
        return self._view.dispatch(request, *args, **kwargs)


class RateLimitDecorator(ViewDecorator):
    """Adds rate limiting to any view"""
    
    def __init__(self, view, requests_per_minute=60):
        super().__init__(view)
        self._rpm = requests_per_minute
    
    def dispatch(self, request, *args, **kwargs):
        client_ip = request.META.get('REMOTE_ADDR')
        cache_key = f"rate_limit:{client_ip}"
        
        # Check rate limit
        requests = cache.get(cache_key, 0)
        if requests >= self._rpm:
            return JsonResponse(
                {'error': 'Rate limit exceeded'}, 
                status=429
            )
        
        # Increment counter
        cache.set(cache_key, requests + 1, timeout=60)
        
        return super().dispatch(request, *args, **kwargs)


class CacheResponseDecorator(ViewDecorator):
    """Caches view responses"""
    
    def __init__(self, view, timeout=300, vary_on_headers=None):
        super().__init__(view)
        self._timeout = timeout
        self._vary = vary_on_headers or []
    
    def dispatch(self, request, *args, **kwargs):
        # Build cache key
        cache_key = self._build_cache_key(request)
        
        # Try cache
        cached = cache.get(cache_key)
        if cached:
            return HttpResponse(
                cached['content'],
                status=cached['status'],
                content_type=cached['content_type']
            )
        
        # Execute view
        response = super().dispatch(request, *args, **kwargs)
        
        # Cache if successful
        if response.status_code == 200:
            cache.set(cache_key, {
                'content': response.content,
                'status': response.status_code,
                'content_type': response.get('Content-Type')
            }, self._timeout)
        
        return response
    
    def _build_cache_key(self, request):
        key_parts = [request.path, request.method]
        for header in self._vary:
            key_parts.append(request.META.get(header, ''))
        return "view:" + ":".join(map(str, key_parts))


class LoggingDecorator(ViewDecorator):
    """Logs request/response details"""
    
    def dispatch(self, request, *args, **kwargs):
        start_time = datetime.now()
        
        print(f"[REQUEST] {request.method} {request.path}")
        
        response = super().dispatch(request, *args, **kwargs)
        
        duration = (datetime.now() - start_time).total_seconds()
        print(f"[RESPONSE] {response.status_code} in {duration:.3f}s")
        
        return response


# Decorator composition utility
def compose_view(view, *decorators):
    """
    Compose multiple decorators: first in list is outermost.
    
    Usage: compose_view(MyView(), RateLimitDecorator, CacheResponseDecorator)
    """
    result = view
    for decorator_class in reversed(decorators):
        result = decorator_class(result)
    return result


# Django usage example
class MyAPIView(View):
    def get(self, request):
        return JsonResponse({'data': 'response'})

# Compose with decorators
DecoratedView = compose_view(
    MyAPIView(),
    LoggingDecorator,
    RateLimitDecorator,
    CacheResponseDecorator
)


# ─────────────────────────────────────────────────────────
# USAGE EXAMPLES
# ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("DECORATOR PATTERN DEMONSTRATIONS")
    print("=" * 60)
    
    # Build complex coffee through decoration
    coffee = SimpleCoffee()
    print(f"Base: {coffee.description()} = ${coffee.cost()}")
    
    # Stack decorators
    coffee = MilkDecorator(coffee, "oat")
    coffee = SugarDecorator(coffee, packets=2)
    coffee = FlavorDecorator(coffee, "vanilla")
    coffee = WhipDecorator(coffee)
    
    print(f"Final: {coffee.description()}")
    print(f"Cost: ${coffee.cost():.2f}")
    print(f"Ingredients: {coffee.ingredients()}")
    
    # With caching decorator
    print("\n--- Cached Decorator ---")
    cached_coffee = CachedCoffeeDecorator(coffee)
    print(f"First access: ${cached_coffee.cost()}")
    print(f"Second access (cached): ${cached_coffee.cost()}")
    print(f"Stats: {cached_coffee.get_stats()}")
```

---

## 7. Facade Pattern
**Intent:** Provide a unified interface to a set of interfaces in a subsystem.

### When to Use Facade

| Scenario | Facade Benefit | Example |
|----------|--------------|---------|
| Complex subsystem | Simplified interface | Payment processing |
| Layered architecture | Clean boundaries | Service layer |
| Legacy system wrapper | Modern interface | Old API wrapper |
| Testing isolation | Mock single point | Test fixtures |

### Implementation: E-Commerce Subsystem Facade

```python
# facade/ecommerce_facade.py
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass
from datetime import datetime
import uuid


# ─────────────────────────────────────────────────────────
# COMPLEX SUBSYSTEMS (Normally scattered across modules)
# ─────────────────────────────────────────────────────────

class InventorySystem:
    """Subsystem 1: Inventory Management"""
    
    def check_stock(self, sku: str, quantity: int, warehouse_id: str = None) -> Dict:
        print(f"[Inventory] Checking {quantity}x {sku}")
        return {
            'available': True,
            'warehouse': warehouse_id or 'W001',
            'reserved_id': str(uuid.uuid4())[:8]
        }
    
    def reserve_stock(self, reservation_id: str, items: List[Dict]) -> bool:
        print(f"[Inventory] Reserving {len(items)} items")
        return True
    
    def release_reservation(self, reservation_id: str) -> bool:
        print(f"[Inventory] Releasing reservation {reservation_id}")
        return True
    
    def update_stock(self, sku: str, delta: int) -> None:
        print(f"[Inventory] Updating {sku} by {delta}")


class PricingEngine:
    """Subsystem 2: Pricing & Promotions"""
    
    def calculate_price(self, sku: str, quantity: int, customer_tier: str) -> Dict:
        base_price = 100.0  # Lookup from DB
        tier_discount = {'bronze': 0, 'silver': 0.05, 'gold': 0.10}[customer_tier]
        
        unit_price = base_price * (1 - tier_discount)
        total = unit_price * quantity
        
        return {
            'unit_price': unit_price,
            'total': total,
            'discount_applied': tier_discount > 0,
            'currency': 'USD'
        }
    
    def apply_coupon(self, subtotal: float, coupon_code: str) -> Dict:
        if coupon_code == 'SAVE20':
            return {'discount': subtotal * 0.20, 'valid': True}
        return {'discount': 0, 'valid': False, 'error': 'Invalid coupon'}


class PaymentGateway:
    """Subsystem 3: Payment Processing"""
    
    def authorize(self, amount: float, card_token: str, metadata: Dict) -> Dict:
        print(f"[Payment] Authorizing ${amount}")
        return {
            'success': True,
            'authorization_id': f"auth_{uuid.uuid4().hex[:12]}",
            'masked_card': '****4242'
        }
    
    def capture(self, authorization_id: str) -> Dict:
        print(f"[Payment] Capturing {authorization_id}")
        return {'success': True, 'transaction_id': f"txn_{uuid.uuid4().hex[:12]}"}
    
    def void(self, authorization_id: str) -> Dict:
        print(f"[Payment] Voiding {authorization_id}")
        return {'success': True}


class ShippingService:
    """Subsystem 4: Shipping & Fulfillment"""
    
    def calculate_rates(self, items: List[Dict], destination: Dict) -> List[Dict]:
        weight = sum(i.get('weight', 1) for i in items)
        return [
            {'carrier': 'UPS', 'service': 'Ground', 'cost': 5.99 * weight, 'days': 5},
            {'carrier': 'FedEx', 'service': '2Day', 'cost': 12.99 * weight, 'days': 2},
            {'carrier': 'UPS', 'service': 'Next Day', 'cost': 24.99 * weight, 'days': 1}
        ]
    
    def create_shipment(self, order_id: str, items: List[Dict], 
                       shipping_method: str, destination: Dict) -> Dict:
        print(f"[Shipping] Creating shipment for {order_id}")
        return {
            'tracking_number': f"1Z{uuid.uuid4().hex[:16].upper()}",
            'carrier': shipping_method.split('_')[0],
            'estimated_delivery': '2024-01-15'
        }


class NotificationService:
    """Subsystem 5: Customer Notifications"""
    
    def send_order_confirmation(self, email: str, order_details: Dict) -> bool:
        print(f"[Notification] Order confirmation to {email}")
        return True
    
    def send_shipping_notification(self, email: str, tracking: str) -> bool:
        print(f"[Notification] Shipping update to {email}")
        return True


class TaxCalculator:
    """Subsystem 6: Tax Compliance"""
    
    def calculate_tax(self, subtotal: float, shipping: float, 
                      destination: Dict) -> Dict:
        rate = 0.08  # Lookup by destination
        tax = (subtotal + shipping) * rate
        return {
            'tax_amount': round(tax, 2),
            'rate': rate,
            'jurisdiction': destination.get('state', 'CA')
        }


# ─────────────────────────────────────────────────────────
# FACADE: Unified Interface
# ─────────────────────────────────────────────────────────

@dataclass
class OrderRequest:
    """Simplified input for facade"""
    customer_email: str
    customer_tier: str
    items: List[Dict]  # [{'sku': '...', 'quantity': 2}]
    shipping_address: Dict
    payment_token: str
    coupon_code: Optional[str] = None
    shipping_preference: str = 'standard'  # standard, express, overnight


@dataclass
class OrderResult:
    """Simplified output from facade"""
    success: bool
    order_id: Optional[str]
    total_charged: Optional[float]
    message: str
    details: Optional[Dict] = None
    error_code: Optional[str] = None


class OrderProcessingFacade:
    """
    Facade: Simplifies complex order processing workflow.
    
    Coordinates 6+ subsystems into single method call.
    """
    
    def __init__(self):
        # Initialize all subsystems
        self._inventory = InventorySystem()
        self._pricing = PricingEngine()
        self._payment = PaymentGateway()
        self._shipping = ShippingService()
        self._notifications = NotificationService()
        self._tax = TaxCalculator()
        
        # State for transaction management
        self._compensation_stack: List[Callable] = []
    
    def place_order(self, request: OrderRequest) -> OrderResult:
        """
        Single method to execute complete order workflow.
        
        Orchestrates: inventory → pricing → tax → payment → shipping → notification
        """
        order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        
        try:
            # Step 1: Check and reserve inventory
            reservation = self._reserve_inventory(request.items)
            self._compensation_stack.append(
                lambda: self._inventory.release_reservation(reservation['reserved_id'])
            )
            
            # Step 2: Calculate pricing
            pricing = self._calculate_pricing(request)
            
            # Step 3: Calculate tax
            tax = self._tax.calculate_tax(
                pricing['subtotal'],
                pricing['shipping'],
                request.shipping_address
            )
            
            total = pricing['subtotal'] + pricing['shipping'] + tax['tax_amount']
            
            # Step 4: Process payment
            payment = self._authorize_payment(total, request.payment_token, order_id)
            self._compensation_stack.append(
                lambda: self._payment.void(payment['authorization_id'])
            )
            
            # Step 5: Capture payment
            capture = self._payment.capture(payment['authorization_id'])
            
            # Step 6: Create shipment
            shipment = self._create_shipment(order_id, request)
            
            # Step 7: Send confirmation
            self._send_confirmation(request.customer_email, {
                'order_id': order_id,
                'total': total,
                'tracking': shipment['tracking_number']
            })
            
            # Clear compensation stack on success
            self._compensation_stack.clear()
            
            return OrderResult(
                success=True,
                order_id=order_id,
                total_charged=total,
                message="Order placed successfully",
                details={
                    'items': request.items,
                    'pricing': pricing,
                    'tax': tax,
                    'shipment': shipment,
                    'payment': {
                        'masked_card': payment['masked_card'],
                        'transaction_id': capture['transaction_id']
                    }
                }
            )
            
        except Exception as e:
            # Execute compensation (rollback) operations
            self._compensate()
            return OrderResult(
                success=False,
                order_id=None,
                total_charged=None,
                message=str(e),
                error_code='ORDER_FAILED'
            )
    
    def _reserve_inventory(self, items: List[Dict]) -> Dict:
        """Internal: Coordinate inventory reservation"""
        reservations = []
        for item in items:
            check = self._inventory.check_stock(item['sku'], item['quantity'])
            if not check['available']:
                raise ValueError(f"Out of stock: {item['sku']}")
            reservations.append(check['reserved_id'])
        
        # Batch reserve
        self._inventory.reserve_stock(reservations[0], items)
        return {'reserved_id': reservations[0]}
    
    def _calculate_pricing(self, request: OrderRequest) -> Dict:
        """Internal: Aggregate pricing calculations"""
        subtotal = 0
        item_prices = []
        
        for item in request.items:
            price = self._pricing.calculate_price(
                item['sku'], 
                item['quantity'],
                request.customer_tier
            )
            subtotal += price['total']
            item_prices.append(price)
        
        # Apply coupon
        discount = 0
        if request.coupon_code:
            coupon_result = self._pricing.apply_coupon(subtotal, request.coupon_code)
            if coupon_result['valid']:
                discount = coupon_result['discount']
        
        # Calculate shipping
        rates = self._shipping.calculate_rates(request.items, request.shipping_address)
        shipping_cost = self._select_shipping_rate(rates, request.shipping_preference)
        
        return {
            'subtotal': round(subtotal - discount, 2),
            'discount': round(discount, 2),
            'shipping': shipping_cost,
            'item_details': item_prices
        }
    
    def _select_shipping_rate(self, rates: List[Dict], preference: str) -> float:
        """Internal: Map preference to rate"""
        mapping = {
            'standard': 0,  # Ground
            'express': 1,   # 2Day
            'overnight': 2  # Next Day
        }
        idx = mapping.get(preference, 0)
        return rates[idx]['cost'] if idx < len(rates) else rates[0]['cost']
    
    def _authorize_payment(self, amount: float, token: str, order_id: str) -> Dict:
        """Internal: Payment authorization"""
        return self._payment.authorize(amount, token, {'order_id': order_id})
    
    def _create_shipment(self, order_id: str, request: OrderRequest) -> Dict:
        """Internal: Shipment creation"""
        return self._shipping.create_shipment(
            order_id,
            request.items,
            request.shipping_preference,
            request.shipping_address
        )
    
    def _send_confirmation(self, email: str, details: Dict):
        """Internal: Notification"""
        self._notifications.send_order_confirmation(email, details)
    
    def _compensate(self):
        """Execute rollback operations in reverse order"""
        print("[Facade] Executing compensation...")
        for operation in reversed(self._compensation_stack):
            try:
                operation()
            except Exception as e:
                print(f"[Facade] Compensation failed: {e}")
        self._compensation_stack.clear()
    
    # Simplified query methods
    def get_order_status(self, order_id: str) -> Dict:
        """Facade method for status checking"""
        return {
            'order_id': order_id,
            'status': 'shipped',
            'estimated_delivery': '2024-01-15'
        }
    
    def cancel_order(self, order_id: str, reason: str) -> bool:
        """Facade method for cancellation"""
        print(f"[Facade] Cancelling {order_id}: {reason}")
        # Coordinate refund, inventory release, notification
        return True


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Service Layer Facade
# ─────────────────────────────────────────────────────────

from django.db import transaction
from django.core.mail import send_mail
from django.conf import settings


class DjangoOrderFacade(OrderProcessingFacade):
    """
    Django-specific extension of the facade.
    
    Integrates with ORM, caching, and Django's transaction system.
    """
    
    def __init__(self):
        super().__init__()
        self._use_django_orm = True
    
    @transaction.atomic
    def place_order(self, request: OrderRequest) -> OrderResult:
        """
        Django version with database transaction support.
        """
        # Create database record first (for idempotency)
        from .models import Order
        order_record = Order.objects.create(
            email=request.customer_email,
            status='processing',
            total=0  # Will update
        )
        
        try:
            result = super().place_order(request)
            
            if result.success:
                order_record.status = 'completed'
                order_record.total = result.total_charged
                order_record.external_id = result.order_id
                order_record.save()
            else:
                order_record.status = 'failed'
                order_record.notes = result.message
                order_record.save()
            
            return result
            
        except Exception as e:
            order_record.status = 'error'
            order_record.save()
            raise
    
    def _send_confirmation(self, email: str, details: Dict):
        """Override with Django email"""
        send_mail(
            subject=f"Order Confirmation: {details['order_id']}",
            message=f"Your order is confirmed. Total: ${details['total']}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True
        )


# Usage
if __name__ == "__main__":
    print("FACADE PATTERN DEMONSTRATION")
    print("=" * 60)
    
    facade = OrderProcessingFacade()
    
    request = OrderRequest(
        customer_email="customer@example.com",
        customer_tier="gold",
        items=[{'sku': 'LAPTOP-001', 'quantity': 1, 'weight': 5}],
        shipping_address={
            'street': '123 Main St',
            'city': 'San Francisco',
            'state': 'CA',
            'zip': '94102'
        },
        payment_token="tok_visa_4242",
        coupon_code="SAVE20",
        shipping_preference="express"
    )
    
    result = facade.place_order(request)
    print(f"\nResult: {result.success}")
    if result.success:
        print(f"Order ID: {result.order_id}")
        print(f"Total: ${result.total_charged}")
        print(f"Details: {result.details}")
```

---

## 8. Composite Pattern
**Intent:** Compose objects into tree structures to represent part-whole hierarchies.

### When to Use Composite

| Structure | Use Composite | Alternative |
|-----------|-------------|-------------|
| File system (files + folders) | ✅ Yes | - |
| Organization hierarchy | ✅ Yes | - |
| UI components (widgets + containers) | ✅ Yes | - |
| Simple list without nesting | ❌ No | Iterator |
| Flat structure with categories | ❌ No | GroupBy |

### Implementation: Document System with Permissions

```python
# composite/document_system.py
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Iterator
from dataclasses import dataclass, field
from datetime import datetime
import json


# ─────────────────────────────────────────────────────────
# COMPONENT INTERFACE
# ─────────────────────────────────────────────────────────

class DocumentComponent(ABC):
    """
    Component: Common interface for leaf and composite objects.
    
    Implements default behavior and manages parent references.
    """
    
    def __init__(self, name: str, owner: str):
        self.name = name
        self.owner = owner
        self.created_at = datetime.now()
        self._parent: Optional['DocumentComponent'] = None
    
    @property
    def parent(self) -> Optional['DocumentComponent']:
        return self._parent
    
    @parent.setter
    def parent(self, parent: Optional['DocumentComponent']):
        self._parent = parent
    
    @property
    def path(self) -> str:
        """Calculate full path from root"""
        if self._parent:
            return f"{self._parent.path}/{self.name}"
        return self.name
    
    @abstractmethod
    def size(self) -> int:
        """Return size in bytes (leaf) or total (composite)"""
        pass
    
    @abstractmethod
    def display(self, indent: int = 0) -> str:
        """Render structure"""
        pass
    
    @abstractmethod
    def search(self, keyword: str) -> List['DocumentComponent']:
        """Search operation"""
        pass
    
    @abstractmethod
    def permissions(self) -> Dict[str, List[str]]:
        """Get effective permissions"""
        pass
    
    def is_composite(self) -> bool:
        """Check if can have children"""
        return False


# ─────────────────────────────────────────────────────────
# LEAF: File (cannot have children)
# ─────────────────────────────────────────────────────────

class File(DocumentComponent):
    """Leaf: Represents a file"""
    
    def __init__(self, name: str, owner: str, content: str = ""):
        super().__init__(name, owner)
        self.content = content
        self._permissions: Dict[str, List[str]] = {
            owner: ['read', 'write', 'delete']
        }
    
    def size(self) -> int:
        return len(self.content.encode('utf-8'))
    
    def display(self, indent: int = 0) -> str:
        prefix = "  " * indent
        return f"{prefix}📄 {self.name} ({self.size()} bytes)"
    
    def search(self, keyword: str) -> List[DocumentComponent]:
        """Leaf implements search on its own content"""
        if keyword.lower() in self.content.lower():
            return [self]
        return []
    
    def permissions(self) -> Dict[str, List[str]]:
        """Leaf returns its own permissions"""
        return self._permissions.copy()
    
    def grant_permission(self, user: str, actions: List[str]):
        self._permissions[user] = actions
    
    def read(self) -> str:
        return self.content
    
    def write(self, content: str):
        self.content = content


# ─────────────────────────────────────────────────────────
# COMPOSITE: Folder (can contain children)
# ─────────────────────────────────────────────────────────

class Folder(DocumentComponent):
    """Composite: Can contain files and other folders"""
    
    def __init__(self, name: str, owner: str):
        super().__init__(name, owner)
        self._children: List[DocumentComponent] = []
        self._permissions: Dict[str, List[str]] = {
            owner: ['read', 'write', 'delete', 'admin']
        }
    
    def add(self, component: DocumentComponent) -> 'Folder':
        """Add child and set parent reference"""
        self._children.append(component)
        component.parent = self
        return self
    
    def remove(self, component: DocumentComponent) -> None:
        """Remove child and clear parent"""
        self._children.remove(component)
        component.parent = None
    
    def get_children(self) -> List[DocumentComponent]:
        return self._children.copy()
    
    def is_composite(self) -> bool:
        return True
    
    def size(self) -> int:
        """Composite: Sum of all children"""
        return sum(child.size() for child in self._children)
    
    def display(self, indent: int = 0) -> str:
        """Composite: Display self + all children"""
        prefix = "  " * indent
        lines = [f"{prefix}📁 {self.name}/ ({self.size()} bytes total)"]
        
        for child in self._children:
            lines.append(child.display(indent + 1))
        
        return "\n".join(lines)
    
    def search(self, keyword: str) -> List[DocumentComponent]:
        """Composite: Search self + delegate to children"""
        results = []
        
        # Check if keyword matches folder name
        if keyword.lower() in self.name.lower():
            results.append(self)
        
        # Delegate to all children
        for child in self._children:
            results.extend(child.search(keyword))
        
        return results
    
    def permissions(self) -> Dict[str, List[str]]:
        """
        Composite: Merge own permissions with parent's.
        Demonstrates how composites can modify behavior.
        """
        perms = self._permissions.copy()
        
        # Inherit from parent (simplified)
        if self._parent:
            parent_perms = self._parent.permissions()
            for user, actions in parent_perms.items():
                if user not in perms:
                    perms[user] = actions
                else:
                    # Merge permissions
                    perms[user] = list(set(perms[user] + actions))
        
        return perms
    
    def __iter__(self) -> Iterator[DocumentComponent]:
        """Make folder iterable (depth-first)"""
        for child in self._children:
            yield child
            if isinstance(child, Folder):
                yield from child
    
    def find_by_name(self, name: str) -> Optional[DocumentComponent]:
        """Utility: Find component by name in tree"""
        for component in self:
            if component.name == name:
                return component
        return None


# ─────────────────────────────────────────────────────────
# ADVANCED: Permission-Aware Composite with Visitor
# ─────────────────────────────────────────────────────────

class PermissionVisitor:
    """
    Visitor: Separates permission logic from document structure.
    
    Allows complex permission calculations without polluting component classes.
    """
    
    def __init__(self, user: str):
        self.user = user
        self._results: List[Dict] = []
    
    def visit_file(self, file: File) -> bool:
        perms = file.permissions()
        has_access = self.user in perms and 'read' in perms[self.user]
        self._results.append({
            'name': file.name,
            'path': file.path,
            'access': has_access,
            'permissions': perms.get(self.user, [])
        })
        return has_access
    
    def visit_folder(self, folder: Folder) -> bool:
        perms = folder.permissions()
        has_access = self.user in perms and 'read' in perms[self.user]
        
        # Check children only if folder is accessible
        if has_access:
            for child in folder.get_children():
                if isinstance(child, File):
                    self.visit_file(child)
                else:
                    self.visit_folder(child)
        
        self._results.append({
            'name': folder.name,
            'path': folder.path,
            'access': has_access,
            'child_count': len(folder.get_children()) if has_access else None
        })
        return has_access
    
    def get_results(self) -> List[Dict]:
        return self._results


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: ORM-Based Composite
# ─────────────────────────────────────────────────────────

from django.db import models
from mptt.models import MPTTModel, TreeForeignKey


class DocumentNode(MPTTModel):
    """
    Django MPTT model for tree structure in database.
    
    MPTT (Modified Preorder Tree Traversal) for efficient tree queries.
    """
    NODE_TYPES = [
        ('file', 'File'),
        ('folder', 'Folder'),
    ]
    
    name = models.CharField(max_length=255)
    node_type = models.CharField(max_length=10, choices=NODE_TYPES)
    parent = TreeForeignKey('self', on_delete=models.CASCADE, 
                            null=True, blank=True, related_name='children')
    content = models.TextField(blank=True)  # For files
    owner = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    size = models.IntegerField(default=0)  # Calculated for folders
    created_at = models.DateTimeField(auto_now_add=True)
    
    class MPTTMeta:
        order_insertion_by = ['name']
    
    def calculate_size(self) -> int:
        """Recalculate size for folders"""
        if self.node_type == 'file':
            return len(self.content.encode('utf-8'))
        
        total = sum(child.calculate_size() for child in self.get_children())
        self.size = total
        self.save()
        return total
    
    def to_component(self) -> DocumentComponent:
        """Convert ORM model to Composite pattern object"""
        if self.node_type == 'file':
            return File(self.name, self.owner.username, self.content)
        
        folder = Folder(self.name, self.owner.username)
        for child in self.get_children():
            folder.add(child.to_component())
        return folder
    
    def get_ancestors_with_permissions(self):
        """Get all ancestors for permission inheritance"""
        return self.get_ancestors(include_self=True)


# Django service using composite pattern
class DocumentService:
    def __init__(self):
        self.root = Folder("root", "system")
    
    def build_from_orm(self, root_folder_id: int) -> Folder:
        """Build composite tree from Django ORM"""
        orm_root = DocumentNode.objects.get(id=root_folder_id)
        return orm_root.to_component()
    
    def search_documents(self, keyword: str, user: str) -> List[Dict]:
        """Search with permission filtering"""
        visitor = PermissionVisitor(user)
        
        # Visit all accessible documents
        for child in self.root.get_children():
            if isinstance(child, Folder):
                visitor.visit_folder(child)
            else:
                visitor.visit_file(child)
        
        # Filter search results
        results = []
        for item in visitor.get_results():
            if keyword.lower() in item['name'].lower() and item['access']:
                results.append(item)
        
        return results


# Usage
if __name__ == "__main__":
    print("COMPOSITE PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Build document tree
    root = Folder("Documents", "alice")
    
    projects = Folder("Projects", "alice")
    projects.add(File("README.md", "alice", "# Project Overview"))
    projects.add(File("todo.txt", "alice", "- Fix bugs\n- Write docs"))
    
    reports = Folder("Reports", "alice")
    reports.add(File("Q1.pdf", "alice", "PDF content..."))
    reports.add(File("Q2.pdf", "alice", "More PDF content..."))
    
    root.add(projects)
    root.add(reports)
    root.add(File("notes.txt", "alice", "Personal notes"))
    
    # Display tree
    print(root.display())
    
    # Search
    print("\n--- Search for 'PDF' ---")
    results = root.search("PDF")
    for r in results:
        print(f"  Found: {r.path}")
    
    # Calculate total size
    print(f"\nTotal size: {root.size()} bytes")
    
    # Permissions with visitor
    print("\n--- Permission Audit ---")
    visitor = PermissionVisitor("alice")
    visitor.visit_folder(root)
    for item in visitor.get_results():
        print(f"  {item['path']}: {item['permissions']}")
```

---

## 9. Bridge Pattern
**Intent:** Decouple abstraction from implementation so both can vary independently.

### Bridge vs Adapter vs Strategy

| Pattern | Purpose | Relationship |
|---------|---------|------------|
| **Bridge** | Separate abstraction and implementation hierarchy | Designed upfront, both vary |
| **Adapter** | Make incompatible interfaces work together | Retrofit, single conversion |
| **Strategy** | Interchangeable algorithms | Behavior varies, context fixed |

### Implementation: Cross-Platform UI with Bridge

```python
# bridge/ui_bridge.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


# ─────────────────────────────────────────────────────────
# IMPLEMENTATION HIERARCHY (Rendering engines)
# ─────────────────────────────────────────────────────────

class RenderEngine(ABC):
    """
    Implementation: Defines how to render primitives.
    
    This hierarchy can evolve independently of UI widgets.
    """
    
    @abstractmethod
    def render_button(self, x: int, y: int, width: int, height: int, 
                      text: str, style: Dict) -> str: pass
    
    @abstractmethod
    def render_text(self, x: int, y: int, text: str, font: str, 
                    size: int, color: str) -> str: pass
    
    @abstractmethod
    def render_image(self, x: int, y: int, path: str, width: int, 
                     height: int) -> str: pass
    
    @abstractmethod
    def render_container_start(self, x: int, y: int, width: int, 
                              height: int, layout: str) -> str: pass
    
    @abstractmethod
    def render_container_end(self) -> str: pass
    
    @abstractmethod
    def initialize(self) -> None: pass
    
    @abstractmethod
    def finalize(self) -> str: pass


class HTMLRenderEngine(RenderEngine):
    """Concrete Implementation: HTML/CSS output"""
    
    def __init__(self):
        self._buffer: List[str] = []
        self._indent = 0
    
    def initialize(self):
        self._buffer.append("<!DOCTYPE html><html><body>")
        self._indent += 1
    
    def _add(self, content: str):
        indent = "  " * self._indent
        self._buffer.append(f"{indent}{content}")
    
    def render_button(self, x, y, width, height, text, style):
        css = f"position:absolute;left:{x}px;top:{y}px;width:{width}px;height:{height}px"
        self._add(f'<button style="{css}">{text}</button>')
    
    def render_text(self, x, y, text, font, size, color):
        css = f"position:absolute;left:{x}px;top:{y}px;font-family:{font};font-size:{size}px;color:{color}"
        self._add(f'<span style="{css}">{text}</span>')
    
    def render_image(self, x, y, path, width, height):
        css = f"position:absolute;left:{x}px;top:{y}px"
        self._add(f'<img src="{path}" style="{css}" width="{width}" height="{height}"/>')
    
    def render_container_start(self, x, y, width, height, layout):
        css = f"position:absolute;left:{x}px;top:{y}px;width:{width}px;height:{height}px"
        self._add(f'<div style="{css}">')
        self._indent += 1
    
    def render_container_end(self):
        self._indent -= 1
        self._add('</div>')
    
    def finalize(self) -> str:
        self._buffer.append("</body></html>")
        return "\n".join(self._buffer)


class SVGRenderEngine(RenderEngine):
    """Concrete Implementation: SVG vector graphics"""
    
    def __init__(self):
        self._elements: List[str] = []
        self._width = 800
        self._height = 600
    
    def initialize(self):
        self._elements.append(
            f'<svg width="{self._width}" height="{self._height}" '
            'xmlns="http://www.w3.org/2000/svg">'
        )
    
    def render_button(self, x, y, width, height, text, style):
        fill = style.get('background', '#ccc')
        rx = style.get('border_radius', 4)
        self._elements.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'fill="{fill}" rx="{rx}"/>'
            f'<text x="{x + width/2}" y="{y + height/2}" '
            f'text-anchor="middle" dominant-baseline="middle">{text}</text>'
        )
    
    def render_text(self, x, y, text, font, size, color):
        self._elements.append(
            f'<text x="{x}" y="{y}" font-family="{font}" '
            f'font-size="{size}" fill="{color}">{text}</text>'
        )
    
    def render_image(self, x, y, path, width, height):
        self._elements.append(
            f'<image href="{path}" x="{x}" y="{y}" '
            f'width="{width}" height="{height}"/>'
        )
    
    def render_container_start(self, x, y, width, height, layout):
        self._elements.append(f'<g transform="translate({x},{y})">')
    
    def render_container_end(self):
        self._elements.append('</g>')
    
    def finalize(self) -> str:
        self._elements.append('</svg>')
        return "\n".join(self._elements)


class ConsoleRenderEngine(RenderEngine):
    """Concrete Implementation: ASCII art for terminal"""
    
    def __init__(self):
        self._lines: List[str] = []
        self._canvas = [[' ' for _ in range(80)] for _ in range(24)]
    
    def initialize(self):
        pass
    
    def render_button(self, x, y, width, height, text, style):
        # Draw box
        for i in range(width):
            self._canvas[y][x + i] = '-'
            self._canvas[y + height - 1][x + i] = '-'
        for i in range(height):
            self._canvas[y + i][x] = '|'
            self._canvas[y + i][x + width - 1] = '|'
        
        # Add text
        text_x = x + (width - len(text)) // 2
        for i, char in enumerate(text):
            if text_x + i < x + width - 1:
                self._canvas[y + height // 2][text_x + i] = char
    
    def render_text(self, x, y, text, font, size, color):
        for i, char in enumerate(text):
            if x + i < 80:
                self._canvas[y][x + i] = char
    
    def render_image(self, x, y, path, width, height):
        # Represent image as [IMG]
        label = "[IMG]"
        text_x = x + (width - len(label)) // 2
        for i, char in enumerate(label):
            self._canvas[y + height // 2][text_x + i] = char
    
    def render_container_start(self, x, y, width, height, layout):
        # Draw container border
        for i in range(width):
            self._canvas[y][x + i] = '#'
            self._canvas[y + height - 1][x + i] = '#'
        for i in range(height):
            self._canvas[y + i][x] = '#'
            self._canvas[y + i][x + width - 1] = '#'
    
    def render_container_end(self):
        pass
    
    def finalize(self) -> str:
        return "\n".join("".join(row) for row in self._canvas)


# ─────────────────────────────────────────────────────────
# ABSTRACTION HIERARCHY (UI Widgets)
# ─────────────────────────────────────────────────────────

class UIWidget(ABC):
    """
    Abstraction: Defines widget interface.
    
    Maintains reference to implementation (RenderEngine).
    """
    
    def __init__(self, engine: RenderEngine, x: int = 0, y: int = 0):
        self._engine = engine
        self.x = x
        self.y = y
        self.width = 100
        self.height = 30
        self.visible = True
        self._style: Dict[str, Any] = {}
    
    @abstractmethod
    def render(self) -> None:
        """Delegate to implementation"""
        pass
    
    def set_style(self, **kwargs):
        self._style.update(kwargs)
        return self
    
    def move(self, x: int, y: int):
        self.x = x
        self.y = y
        return self


class Button(UIWidget):
    """Refined Abstraction: Button widget"""
    
    def __init__(self, engine: RenderEngine, x: int, y: int, text: str):
        super().__init__(engine, x, y)
        self.text = text
        self.width = len(text) * 10 + 20
        self.height = 30
        self._on_click: Optional[callable] = None
    
    def render(self):
        if not self.visible:
            return
        self._engine.render_button(
            self.x, self.y, self.width, self.height,
            self.text, self._style
        )
    
    def on_click(self, handler: callable):
        self._on_click = handler
        return self


class Label(UIWidget):
    """Refined Abstraction: Text label"""
    
    def __init__(self, engine: RenderEngine, x: int, y: int, 
                 text: str, font_size: int = 14):
        super().__init__(engine, x, y)
        self.text = text
        self.font_size = font_size
        self.font = "Arial"
        self.color = "#000"
    
    def render(self):
        if not self.visible:
            return
        self._engine.render_text(
            self.x, self.y, self.text,
            self.font, self.font_size, self.color
        )


class Image(UIWidget):
    """Refined Abstraction: Image display"""
    
    def __init__(self, engine: RenderEngine, x: int, y: int, 
                 path: str, width: int, height: int):
        super().__init__(engine, x, y)
        self.path = path
        self.width = width
        self.height = height
    
    def render(self):
        if not self.visible:
            return
        self._engine.render_image(
            self.x, self.y, self.path,
            self.width, self.height
        )


class Container(UIWidget):
    """
    Refined Abstraction: Can contain other widgets.
    
    Demonstrates composite + bridge working together.
    """
    
    def __init__(self, engine: RenderEngine, x: int, y: int, 
                 width: int, height: int, layout: str = "absolute"):
        super().__init__(engine, x, y)
        self.width = width
        self.height = height
        self.layout = layout
        self._children: List[UIWidget] = []
    
    def add(self, widget: UIWidget) -> 'Container':
        widget._engine = self._engine  # Share same implementation
        self._children.append(widget)
        return self
    
    def render(self):
        if not self.visible:
            return
        
        # Render container
        self._engine.render_container_start(
            self.x, self.y, self.width, self.height, self.layout
        )
        
        # Render children
        for child in self._children:
            child.render()
        
        self._engine.render_container_end()
    
    def find_widget(self, predicate) -> Optional[UIWidget]:
        for child in self._children:
            if predicate(child):
                return child
            if isinstance(child, Container):
                found = child.find_widget(predicate)
                if found:
                    return found
        return None


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Multi-Format Report Generator
# ─────────────────────────────────────────────────────────

class ReportData:
    """Abstraction for report content"""
    def __init__(self, title: str, data: List[Dict]):
        self.title = title
        self.data = data


class ReportRenderer(ABC):
    """Implementation for report formats"""
    @abstractmethod
    def render_header(self, title: str): pass
    @abstractmethod
    def render_row(self, row: Dict): pass
    @abstractmethod
    def render_footer(self, stats: Dict): pass
    @abstractmethod
    def get_output(self) -> str: pass


class PDFReportRenderer(ReportRenderer):
    def __init__(self):
        from reportlab.lib import pagesizes
        from reportlab.pdfgen import canvas
        self.canvas = canvas.Canvas("report.pdf", pagesize=pagesizes.letter)
        self.y = 750
    
    def render_header(self, title: str):
        self.canvas.setFont("Helvetica-Bold", 16)
        self.canvas.drawString(72, self.y, title)
        self.y -= 30
    
    def render_row(self, row: Dict):
        self.canvas.setFont("Helvetica", 10)
        text = " | ".join(f"{k}: {v}" for k, v in row.items())
        self.canvas.drawString(72, self.y, text)
        self.y -= 15
    
    def render_footer(self, stats: Dict):
        self.y -= 20
        self.canvas.setFont("Helvetica-Oblique", 10)
        self.canvas.drawString(72, self.y, f"Total: {stats.get('count', 0)}")
    
    def get_output(self) -> str:
        self.canvas.save()
        return "report.pdf"


class ExcelReportRenderer(ReportRenderer):
    def __init__(self):
        import openpyxl
        self.wb = openpyxl.Workbook()
        self.ws = self.wb.active
        self.row = 1
    
    def render_header(self, title: str):
        self.ws.cell(row=self.row, column=1, value=title)
        self.ws.cell(row=self.row, column=1).font = openpyxl.styles.Font(bold=True, size=14)
        self.row += 2
    
    def render_row(self, data: Dict):
        col = 1
        for key, value in data.items():
            self.ws.cell(row=self.row, column=col, value=value)
            col += 1
        self.row += 1
    
    def render_footer(self, stats: Dict):
        self.row += 1
        self.ws.cell(row=self.row, column=1, value=f"Total: {stats.get('count', 0)}")
    
    def get_output(self) -> str:
        self.wb.save("report.xlsx")
        return "report.xlsx"


class ReportGenerator:
    """
    Bridge: Report data (abstraction) + Renderer (implementation)
    """
    
    def __init__(self, data: ReportData, renderer: ReportRenderer):
        self._data = data
        self._renderer = renderer
    
    def generate(self) -> str:
        self._renderer.render_header(self._data.title)
        
        for row in self._data.data:
            self._renderer.render_row(row)
        
        self._renderer.render_footer({'count': len(self._data.data)})
        return self._renderer.get_output()


# Usage
if __name__ == "__main__":
    print("BRIDGE PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Same UI, different renderers
    engines = [
        ("HTML", HTMLRenderEngine()),
        ("SVG", SVGRenderEngine()),
        ("Console", ConsoleRenderEngine())
    ]
    
    for name, engine in engines:
        print(f"\n--- {name} Output ---")
        engine.initialize()
        
        # Build UI
        container = Container(engine, 10, 10, 400, 300, "vertical")
        container.add(
            Label(engine, 20, 20, "Welcome!", 18)
                .set_style(color="#333")
        )
        container.add(
            Button(engine, 20, 50, "Click Me")
                .set_style(background="#007bff", border_radius=4)
        )
        container.add(
            Image(engine, 20, 90, "logo.png", 100, 50)
        )
        
        container.render()
        output = engine.finalize()
        print(output[:500] + "..." if len(output) > 500 else output)
```

---

# PART IV: BEHAVIORAL PATTERNS
## Algorithms and Communication

---

## 10. Strategy Pattern
**Intent:** Define a family of algorithms, encapsulate each one, and make them interchangeable.

### Strategy vs State vs Template Method

| Pattern | Focus | Runtime Change | Implementation |
|---------|-------|---------------|----------------|
| **Strategy** | Algorithm family | Yes, by client | Composition |
| **State** | Object state behavior | Yes, automatic | State classes |
| **Template Method** | Algorithm skeleton | No (inheritance) | Inheritance |

### Implementation: Payment & Pricing Strategies

```python
# strategies/pricing_strategies.py
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import json


# ─────────────────────────────────────────────────────────
# STRATEGY INTERFACE
# ─────────────────────────────────────────────────────────

class PricingStrategy(ABC):
    """
    Strategy: Interface for all pricing algorithms.
    
    Context uses this interface, unaware of concrete implementations.
    """
    
    @abstractmethod
    def calculate_price(self, base_price: float, quantity: int, 
                        context: Dict) -> Dict:
        """
        Calculate final price with breakdown.
        
        Returns: {
            'base_total': float,
            'discount_amount': float,
            'final_total': float,
            'breakdown': List[Dict],
            'strategy_name': str
        }
        """
        pass
    
    @abstractmethod
    def is_eligible(self, context: Dict) -> bool:
        """Check if this strategy applies to given context"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass


# ─────────────────────────────────────────────────────────
# CONCRETE STRATEGIES
# ─────────────────────────────────────────────────────────

class StandardPricing(PricingStrategy):
    """Strategy: No discounts, straightforward calculation"""
    
    @property
    def name(self) -> str:
        return "standard"
    
    def is_eligible(self, context: Dict) -> bool:
        return True  # Always eligible as fallback
    
    def calculate_price(self, base_price: float, quantity: int, 
                        context: Dict) -> Dict:
        base_total = base_price * quantity
        
        return {
            'base_total': base_total,
            'discount_amount': 0.0,
            'final_total': base_total,
            'breakdown': [{
                'description': f'{quantity} x ${base_price}',
                'amount': base_total
            }],
            'strategy_name': self.name
        }


class VolumeDiscountStrategy(PricingStrategy):
    """
    Strategy: Tiered volume discounts.
    More quantity = bigger discount percentage.
    """
    
    TIERS = [
        (10, 0.05),   # 5% off for 10+
        (50, 0.10),   # 10% off for 50+
        (100, 0.15),  # 15% off for 100+
        (500, 0.20),  # 20% off for 500+
    ]
    
    @property
    def name(self) -> str:
        return "volume_discount"
    
    def is_eligible(self, context: Dict) -> bool:
        return context.get('quantity', 0) >= 10
    
    def calculate_price(self, base_price: float, quantity: int, 
                        context: Dict) -> Dict:
        # Find applicable tier
        discount_rate = 0
        for min_qty, rate in self.TIERS:
            if quantity >= min_qty:
                discount_rate = rate
        
        base_total = base_price * quantity
        discount_amount = base_total * discount_rate
        final_total = base_total - discount_amount
        
        return {
            'base_total': base_total,
            'discount_amount': discount_amount,
            'final_total': final_total,
            'breakdown': [
                {'description': f'{quantity} x ${base_price}', 'amount': base_total},
                {'description': f'Volume discount ({discount_rate:.0%})', 'amount': -discount_amount}
            ],
            'strategy_name': self.name,
            'tier_applied': f'{int(discount_rate*100)}%'
        }


class SeasonalPromotionStrategy(PricingStrategy):
    """Strategy: Time-based promotional pricing"""
    
    def __init__(self, season: str, discount_percent: float, 
                 start_date: datetime, end_date: datetime):
        self.season = season
        self.discount_percent = discount_percent
        self.start_date = start_date
        self.end_date = end_date
    
    @property
    def name(self) -> str:
        return f"seasonal_{self.season}"
    
    def is_eligible(self, context: Dict) -> bool:
        now = context.get('current_time', datetime.now())
        in_season = self.start_date <= now <= self.end_date
        category_match = context.get('category') in ['apparel', 'home']
        return in_season and category_match
    
    def calculate_price(self, base_price: float, quantity: int, 
                        context: Dict) -> Dict:
        base_total = base_price * quantity
        discount_amount = base_total * self.discount_percent
        final_total = base_total - discount_amount
        
        return {
            'base_total': base_total,
            'discount_amount': discount_amount,
            'final_total': final_total,
            'breakdown': [
                {'description': f'{quantity} x ${base_price}', 'amount': base_total},
                {'description': f'{self.season} sale ({self.discount_percent:.0%} off)', 'amount': -discount_amount}
            ],
            'strategy_name': self.name,
            'promotion_period': f'{self.start_date.date()} to {self.end_date.date()}'
        }


class MemberLoyaltyStrategy(PricingStrategy):
    """Strategy: Customer tier-based pricing"""
    
    TIER_BENEFITS = {
        'bronze': {'discount': 0.05, 'points_multiplier': 1},
        'silver': {'discount': 0.10, 'points_multiplier': 1.5},
        'gold': {'discount': 0.15, 'points_multiplier': 2},
        'platinum': {'discount': 0.20, 'points_multiplier': 3, 'free_shipping': True}
    }
    
    @property
    def name(self) -> str:
        return "member_loyalty"
    
    def is_eligible(self, context: Dict) -> bool:
        return context.get('customer_tier') in self.TIER_BENEFITS
    
    def calculate_price(self, base_price: float, quantity: int, 
                        context: Dict) -> Dict:
        tier = context['customer_tier']
        benefits = self.TIER_BENEFITS[tier]
        
        base_total = base_price * quantity
        discount_amount = base_total * benefits['discount']
        final_total = base_total - discount_amount
        
        breakdown = [
            {'description': f'{quantity} x ${base_price}', 'amount': base_total},
            {'description': f'{tier.title()} member discount ({benefits["discount"]:.0%})', 'amount': -discount_amount}
        ]
        
        # Add free shipping note for platinum
        if benefits.get('free_shipping'):
            breakdown.append({'description': 'Free shipping (Platinum)', 'amount': 0})
        
        return {
            'base_total': base_total,
            'discount_amount': discount_amount,
            'final_total': final_total,
            'breakdown': breakdown,
            'strategy_name': self.name,
            'customer_tier': tier,
            'points_earned': int(final_total * benefits['points_multiplier'])
        }


class BundleStrategy(PricingStrategy):
    """Strategy: Buy X get Y pricing"""
    
    def __init__(self, buy_quantity: int, get_quantity: int, 
                 bundle_price: float):
        self.buy_quantity = buy_quantity
        self.get_quantity = get_quantity
        self.bundle_price = bundle_price
    
    @property
    def name(self) -> str:
        return f"bundle_{self.buy_quantity}_get_{self.get_quantity}"
    
    def is_eligible(self, context: Dict) -> bool:
        return context.get('quantity', 0) >= self.buy_quantity
    
    def calculate_price(self, base_price: float, quantity: int, 
                        context: Dict) -> Dict:
        # Calculate how many complete bundles
        bundle_size = self.buy_quantity + self.get_quantity
        complete_bundles = quantity // bundle_size
        remainder = quantity % bundle_size
        
        # Calculate pricing
        bundle_cost = complete_bundles * self.bundle_price
        remainder_cost = remainder * base_price
        final_total = bundle_cost + remainder_cost
        
        # What they would have paid
        base_total = quantity * base_price
        discount_amount = base_total - final_total
        
        return {
            'base_total': base_total,
            'discount_amount': discount_amount,
            'final_total': final_total,
            'breakdown': [
                {'description': f'{complete_bundles} bundles ({self.buy_quantity}+{self.get_quantity}) @ ${self.bundle_price}', 'amount': bundle_cost},
                {'description': f'{remainder} additional @ ${base_price}', 'amount': remainder_cost}
            ],
            'strategy_name': self.name,
            'bundles_applied': complete_bundles,
            'free_items': complete_bundles * self.get_quantity
        }


# ─────────────────────────────────────────────────────────
# CONTEXT: Uses strategies interchangeably
# ─────────────────────────────────────────────────────────

class PricingEngine:
    """
    Context: Maintains reference to current strategy.
    
    Client can change strategy at runtime.
    """
    
    def __init__(self, strategies: Optional[List[PricingStrategy]] = None):
        self._strategies = strategies or []
        self._default_strategy = StandardPricing()
        self._selection_history: List[Dict] = []
    
    def add_strategy(self, strategy: PricingStrategy):
        """Register a new pricing strategy"""
        self._strategies.append(strategy)
        return self
    
    def select_strategy(self, context: Dict) -> PricingStrategy:
        """
        Auto-select best eligible strategy.
        Can be overridden by client.
        """
        # Check for explicit override
        if 'force_strategy' in context:
            forced = next((s for s in self._strategies 
                          if s.name == context['force_strategy']), None)
            if forced:
                return forced
        
        # Find all eligible strategies
        eligible = [s for s in self._strategies if s.is_eligible(context)]
        
        if not eligible:
            return self._default_strategy
        
        # Select strategy with highest discount
        best_strategy = max(eligible, 
                           key=lambda s: self._estimate_discount(s, context))
        
        self._selection_history.append({
            'timestamp': datetime.now(),
            'selected': best_strategy.name,
            'eligible': [s.name for s in eligible],
            'context': context
        })
        
        return best_strategy
    
    def _estimate_discount(self, strategy: PricingStrategy, context: Dict) -> float:
        """Quick estimate for strategy comparison"""
        try:
            result = strategy.calculate_price(
                context.get('base_price', 100),
                context.get('quantity', 1),
                context
            )
            return result['discount_amount']
        except:
            return 0
    
    def calculate(self, base_price: float, quantity: int, 
                  context: Dict = None) -> Dict:
        """
        Main entry point: select strategy and execute.
        """
        context = context or {}
        context.setdefault('base_price', base_price)
        context.setdefault('quantity', quantity)
        
        strategy = self.select_strategy(context)
        result = strategy.calculate_price(base_price, quantity, context)
        
        # Add metadata
        result['selection_method'] = 'auto' if 'force_strategy' not in context else 'forced'
        result['all_eligible'] = [s.name for s in self._strategies if s.is_eligible(context)]
        
        return result
    
    def get_history(self) -> List[Dict]:
        """Audit trail of strategy selections"""
        return self._selection_history.copy()


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Dynamic Strategy Loading
# ─────────────────────────────────────────────────────────

from django.db import models
from django.conf import settings


class PricingStrategyModel(models.Model):
    """Database-driven strategy configuration"""
    name = models.CharField(max_length=50, unique=True)
    strategy_type = models.CharField(max_length=20, choices=[
        ('volume', 'Volume Discount'),
        ('seasonal', 'Seasonal'),
        ('loyalty', 'Loyalty'),
        ('bundle', 'Bundle'),
    ])
    config = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    
    def to_strategy(self) -> PricingStrategy:
        """Convert DB record to strategy object"""
        if self.strategy_type == 'volume':
            return VolumeDiscountStrategy()
        elif self.strategy_type == 'seasonal':
            return SeasonalPromotionStrategy(
                season=self.config.get('season', 'summer'),
                discount_percent=self.config.get('discount', 0.10),
                start_date=self.start_date or datetime.now(),
                end_date=self.end_date or datetime.now() + timedelta(days=30)
            )
        elif self.strategy_type == 'bundle':
            return BundleStrategy(
                buy_quantity=self.config.get('buy', 2),
                get_quantity=self.config.get('get', 1),
                bundle_price=self.config.get('price', 0)
            )
        # ... etc
        return StandardPricing()


class DynamicPricingEngine(PricingEngine):
    """Loads strategies from database"""
    
    def __init__(self):
        super().__init__()
        self._load_from_db()
    
    def _load_from_db(self):
        active_strategies = PricingStrategyModel.objects.filter(
            is_active=True
        ).order_by('-priority')
        
        for model in active_strategies:
            try:
                strategy = model.to_strategy()
                self.add_strategy(strategy)
            except Exception as e:
                print(f"Failed to load strategy {model.name}: {e}")


# Usage
if __name__ == "__main__":
    print("STRATEGY PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Build engine with multiple strategies
    engine = PricingEngine()
    engine.add_strategy(VolumeDiscountStrategy())
    engine.add_strategy(MemberLoyaltyStrategy())
    engine.add_strategy(BundleStrategy(2, 1, 15.0))
    
    # Test different scenarios
    scenarios = [
        {'base_price': 10, 'quantity': 5, 'customer_tier': 'bronze'},  # Small qty, member
        {'base_price': 10, 'quantity': 25, 'customer_tier': 'silver'}, # Volume + member
        {'base_price': 10, 'quantity': 3, 'customer_tier': 'none'},    # Bundle eligible
        {'base_price': 10, 'quantity': 100},                           # Big volume
    ]
    
    for i, ctx in enumerate(scenarios):
        print(f"\n--- Scenario {i+1}: {ctx} ---")
        result = engine.calculate(ctx['base_price'], ctx['quantity'], ctx)
        print(f"Selected: {result['strategy_name']}")
        print(f"Final price: ${result['final_total']:.2f}")
        print(f"Breakdown: {result['breakdown']}")
```

---

## 11. Observer Pattern
**Intent:** Define one-to-many dependency; when one object changes, all dependents are notified.

### Observer Variations

| Variation | Use Case | Implementation |
|-----------|----------|--------------|
| **Push** | Observer needs specific data | Notification includes data |
| **Pull** | Observer queries subject | Notification is signal only |
| **Change Manager** | Complex subscription logic | Mediator between subjects/observers |
| **Event Channel** | Many-to-many communication | Topic-based messaging |

### Implementation: Event-Driven Order System

```python
# observers/event_system.py
from abc import ABC, abstractmethod
from typing import List, Dict, Callable, Any, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
import threading
import json


# ─────────────────────────────────────────────────────────
# EVENT HIERARCHY
# ─────────────────────────────────────────────────────────

class EventType(Enum):
    ORDER_CREATED = auto()
    ORDER_PAID = auto()
    ORDER_SHIPPED = auto()
    ORDER_CANCELLED = auto()
    INVENTORY_LOW = auto()
    PAYMENT_FAILED = auto()


@dataclass
class DomainEvent:
    """Base class for all domain events"""
    event_type: EventType
    aggregate_id: str
    timestamp: datetime = field(default_factory=datetime.now)
    payload: Dict = field(default_factory=dict)
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'event_type': self.event_type.name,
            'aggregate_id': self.aggregate_id,
            'timestamp': self.timestamp.isoformat(),
            'payload': self.payload,
            'metadata': self.metadata
        }


@dataclass
class OrderCreatedEvent(DomainEvent):
    def __init__(self, order_id: str, customer_id: str, 
                 items: List[Dict], total: float):
        super().__init__(
            event_type=EventType.ORDER_CREATED,
            aggregate_id=order_id,
            payload={
                'customer_id': customer_id,
                'items': items,
                'total': total,
                'item_count': len(items)
            }
        )


@dataclass
class OrderPaidEvent(DomainEvent):
    def __init__(self, order_id: str, amount: float, 
                 payment_method: str, transaction_id: str):
        super().__init__(
            event_type=EventType.ORDER_PAID,
            aggregate_id=order_id,
            payload={
                'amount': amount,
                'payment_method': payment_method,
                'transaction_id': transaction_id
            }
        )


# ─────────────────────────────────────────────────────────
# OBSERVER INTERFACE
# ─────────────────────────────────────────────────────────

class EventHandler(ABC):
    """
    Observer: Interface for all event handlers.
    
    Each handler subscribes to specific event types.
    """
    
    @property
    @abstractmethod
    def subscribed_events(self) -> Set[EventType]:
        """Return set of event types this handler cares about"""
        pass
    
    @abstractmethod
    def handle(self, event: DomainEvent) -> None:
        """Process the event"""
        pass
    
    def can_handle(self, event: DomainEvent) -> bool:
        """Check if this handler can process given event"""
        return event.event_type in self.subscribed_events


# ─────────────────────────────────────────────────────────
# CONCRETE OBSERVERS
# ─────────────────────────────────────────────────────────

class InventoryHandler(EventHandler):
    """Observer: Updates inventory on order events"""
    
    @property
    def subscribed_events(self) -> Set[EventType]:
        return {EventType.ORDER_CREATED, EventType.ORDER_CANCELLED}
    
    def handle(self, event: DomainEvent) -> None:
        if event.event_type == EventType.ORDER_CREATED:
            self._reserve_inventory(event)
        elif event.event_type == EventType.ORDER_CANCELLED:
            self._release_inventory(event)
    
    def _reserve_inventory(self, event: DomainEvent):
        items = event.payload.get('items', [])
        print(f"[Inventory] Reserving {len(items)} items for order {event.aggregate_id}")
        # Update stock levels...
    
    def _release_inventory(self, event: DomainEvent):
        print(f"[Inventory] Releasing reservation for {event.aggregate_id}")


class EmailNotificationHandler(EventHandler):
    """Observer: Sends customer emails"""
    
    @property
    def subscribed_events(self) -> Set[EventType]:
        return {
            EventType.ORDER_CREATED,
            EventType.ORDER_PAID,
            EventType.ORDER_SHIPPED
        }
    
    def handle(self, event: DomainEvent) -> None:
        templates = {
            EventType.ORDER_CREATED: 'order_confirmation',
            EventType.ORDER_PAID: 'payment_receipt',
            EventType.ORDER_SHIPPED: 'shipping_notification'
        }
        
        template = templates.get(event.event_type)
        customer_id = event.payload.get('customer_id', 'unknown')
        
        print(f"[Email] Sending {template} to customer {customer_id}")
        self._send_email(customer_id, template, event.to_dict())
    

    def _send_email(self, customer_id: str, template: str, data: Dict):
        # Integration with email service
        pass


class AnalyticsHandler(EventHandler):
    """Observer: Tracks metrics and analytics"""
    
    @property
    def subscribed_events(self) -> Set[EventType]:
        return {EventType.ORDER_CREATED, EventType.ORDER_PAID, EventType.ORDER_CANCELLED}
    
    def handle(self, event: DomainEvent) -> None:
        # Track in analytics system
        metric_name = f"orders.{event.event_type.name.lower()}"
        value = event.payload.get('total', 1)
        
        print(f"[Analytics] Recording {metric_name}: {value}")
        
        # Real-time dashboard update
        self._update_dashboard(event)
    
    def _update_dashboard(self, event: DomainEvent):
        # WebSocket push to admin dashboard
        pass


class FraudDetectionHandler(EventHandler):
    """Observer: Async fraud risk scoring"""
    
    @property
    def subscribed_events(self) -> Set[EventType]:
        return {EventType.ORDER_CREATED, EventType.ORDER_PAID}
    
    def handle(self, event: DomainEvent) -> None:
        risk_score = self._calculate_risk(event)
        
        if risk_score > 0.8:
            print(f"[Fraud] HIGH RISK detected for order {event.aggregate_id}: {risk_score}")
            self._trigger_manual_review(event)
        elif risk_score > 0.5:
            print(f"[Fraud] Medium risk: {risk_score}")
    
    def _calculate_risk(self, event: DomainEvent) -> float:
        # ML model or rule-based scoring
        factors = {
            'order_total': event.payload.get('total', 0),
            'item_count': event.payload.get('item_count', 0),
            'time_of_day': event.timestamp.hour
        }
        # Simplified scoring
        return min(1.0, factors['order_total'] / 1000)


class AuditLogHandler(EventHandler):
    """Observer: Immutable audit trail"""
    
    @property
    def subscribed_events(self) -> Set[EventType]:
        # Subscribe to ALL events
        return set(EventType)
    
    def handle(self, event: DomainEvent) -> None:
        # Write to append-only log
        log_entry = {
            'timestamp': event.timestamp.isoformat(),
            'event': event.to_dict(),
            'hash': self._calculate_hash(event)
        }
        print(f"[Audit] Logged {event.event_type.name} for {event.aggregate_id}")


# ─────────────────────────────────────────────────────────
# SUBJECT (Event Bus / Change Manager)
# ─────────────────────────────────────────────────────────

class EventBus:
    """
    Subject: Central event distribution system.
    
    Manages subscriptions and notifies observers.
    Supports sync and async delivery.
    """
    
    def __init__(self):
        self._handlers: Dict[EventType, List[EventHandler]] = {
            event_type: [] for event_type in EventType
        }
        self._global_handlers: List[EventHandler] = []
        self._event_history: List[DomainEvent] = []
        self._lock = threading.RLock()
        self._max_history = 1000
    
    def subscribe(self, handler: EventHandler, event_types: List[EventType] = None) -> None:
        """
        Subscribe handler to specific events or all events.
        """
        with self._lock:
            if event_types is None:
                # Global subscription
                self._global_handlers.append(handler)
            else:
                for event_type in event_types:
                    if handler not in self._handlers[event_type]:
                        self._handlers[event_type].append(handler)
    
    def unsubscribe(self, handler: EventHandler) -> None:
        """Remove handler from all subscriptions"""
        with self._lock:
            for handlers in self._handlers.values():
                if handler in handlers:
                    handlers.remove(handler)
            if handler in self._global_handlers:
                self._global_handlers.remove(handler)
    
    def publish(self, event: DomainEvent, async_delivery: bool = False) -> None:
        """
        Publish event to all subscribed handlers.
        
        Args:
            event: The domain event to publish
            async_delivery: If True, deliver asynchronously
        """
        with self._lock:
            self._event_history.append(event)
            if len(self._event_history) > self._max_history:
                self._event_history.pop(0)
        
        # Get relevant handlers
        handlers = self._handlers.get(event.event_type, []).copy()
        global_handlers = self._global_handlers.copy()
        all_handlers = handlers + global_handlers
        
        # Filter by can_handle (for handlers that check event content)
        eligible_handlers = [h for h in all_handlers if h.can_handle(event)]
        
        if async_delivery:
            self._publish_async(event, eligible_handlers)
        else:
            self._publish_sync(event, eligible_handlers)
    
    def _publish_sync(self, event: DomainEvent, handlers: List[EventHandler]) -> None:
        """Synchronous delivery with error handling"""
        for handler in handlers:
            try:
                handler.handle(event)
            except Exception as e:
                print(f"[EventBus] Handler {handler.__class__.__name__} failed: {e}")
                # Continue with other handlers
    
    def _publish_async(self, event: DomainEvent, handlers: List[EventHandler]) -> None:
        """Asynchronous delivery using thread pool"""
        import concurrent.futures
        
        def deliver(handler):
            try:
                handler.handle(event)
            except Exception as e:
                print(f"[EventBus] Async handler failed: {e}")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            executor.map(deliver, handlers)
    
    def get_event_history(self, aggregate_id: str = None, 
                         event_type: EventType = None) -> List[DomainEvent]:
        """Query event history for debugging/replay"""
        events = self._event_history
        
        if aggregate_id:
            events = [e for e in events if e.aggregate_id == aggregate_id]
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        
        return events
    
    def replay_events(self, start_time: datetime, end_time: datetime = None) -> None:
        """Replay historical events (for recovery/testing)"""
        events = [e for e in self._event_history 
                  if e.timestamp >= start_time]
        if end_time:
            events = [e for e in events if e.timestamp <= end_time]
        
        print(f"[EventBus] Replaying {len(events)} events")
        for event in events:
            self.publish(event, async_delivery=False)


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: ORM Events & Celery
# ─────────────────────────────────────────────────────────

from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from django.db import models


class Order(models.Model):
    """Django model that publishes domain events"""
    id = models.CharField(max_length=50, primary_key=True, default=lambda: f"ORD-{uuid.uuid4().hex[:8]}")
    customer_id = models.CharField(max_length=50)
    status = models.CharField(max_length=20, default='pending')
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        is_new = not self.pk or not Order.objects.filter(pk=self.pk).exists()
        super().save(*args, **kwargs)
        
        # Publish event
        if is_new:
            event_bus.publish(OrderCreatedEvent(
                order_id=self.id,
                customer_id=self.customer_id,
                items=[],  # Would fetch from related model
                total=float(self.total)
            ))


# Django signals integration
event_bus = EventBus()

@receiver(post_save, sender=Order)
def order_saved_handler(sender, instance, created, **kwargs):
    """Bridge Django ORM signals to domain event bus"""
    if created:
        # Already handled in save(), but could add more logic here
        pass
    elif instance.status == 'paid':
        event_bus.publish(OrderPaidEvent(
            order_id=instance.id,
            amount=float(instance.total),
            payment_method='credit_card',
            transaction_id=f'txn_{uuid.uuid4().hex[:12]}'
        ))


# Celery async task handler
from celery import shared_task

@shared_task
def async_event_handler(event_dict: Dict):
    """Process events asynchronously via Celery"""
    # Reconstruct event
    event_type = EventType[event_dict['event_type']]
    
    # Route to appropriate handler
    if event_type == EventType.ORDER_CREATED:
        # Process inventory reservation asynchronously
        pass


class CeleryEventBridge:
    """Bridge to push events to Celery workers"""
    
    def __init__(self, event_bus: EventBus):
        self._event_bus = event_bus
        self._event_bus.subscribe(self)
    
    @property
    def subscribed_events(self):
        return {EventType.ORDER_CREATED, EventType.ORDER_PAID}
    
    def can_handle(self, event):
        return True
    
    def handle(self, event: DomainEvent):
        # Offload to Celery
        async_event_handler.delay(event.to_dict())


# Usage
if __name__ == "__main__":
    print("OBSERVER PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Setup event bus
    bus = EventBus()
    
    # Register handlers
    bus.subscribe(InventoryHandler())
    bus.subscribe(EmailNotificationHandler())
    bus.subscribe(AnalyticsHandler())
    bus.subscribe(FraudDetectionHandler())
    bus.subscribe(AuditLogHandler())  # Global handler
    
    # Create and publish event
    event = OrderCreatedEvent(
        order_id="ORD-12345",
        customer_id="CUST-789",
        items=[{'sku': 'LAPTOP', 'qty': 1, 'price': 999.99}],
        total=999.99
    )
    
    print(f"\nPublishing: {event.event_type.name}")
    bus.publish(event)
    
    # Check history
    print(f"\nEvent history: {len(bus.get_event_history())} events")
```

---

## 12. State Pattern
**Intent:** Allow object to alter behavior when internal state changes; object appears to change class.

### State vs Strategy

| Aspect | State | Strategy |
|--------|-------|----------|
| **Focus** | Object lifecycle, transitions | Algorithm selection |
| **Client awareness** | Usually unaware of state | Explicitly chooses strategy |
| **State transitions** | States can trigger transitions | No transitions |
| **Context relationship** | State often changes context | Context fixed |

### Implementation: Order State Machine

```python
# state/order_state_machine.py
from abc import ABC, abstractmethod
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto


# ─────────────────────────────────────────────────────────
# STATE INTERFACE
# ─────────────────────────────────────────────────────────

class OrderState(ABC):
    """
    State: Interface for all order states.
    
    Each state implements behavior specific to that state.
    """
    
    def __init__(self, order: 'Order'):
        self._order = order
    
    @property
    @abstractmethod
    def name(self) -> str: pass
    
    @property
    @abstractmethod
    def allowed_transitions(self) -> List[str]: pass
    
    @abstractmethod
    def can_pay(self) -> bool: pass
    
    @abstractmethod
    def can_ship(self) -> bool: pass
    
    @abstractmethod
    def can_cancel(self) -> bool: pass
    
    @abstractmethod
    def pay(self, payment_details: Dict) -> None: pass
    
    @abstractmethod
    def ship(self, tracking_number: str) -> None: pass
    
    @abstractmethod
    def cancel(self, reason: str) -> None: pass
    
    @abstractmethod
    def refund(self) -> None: pass
    
    def _transition_to(self, new_state: 'OrderState') -> None:
        """Helper to change state"""
        old_state = self._order.state.name
        self._order._state = new_state
        self._order.state_history.append({
            'from': old_state,
            'to': new_state.name,
            'at': datetime.now()
        })
        print(f"[State] Transition: {old_state} → {new_state.name}")


# ─────────────────────────────────────────────────────────
# CONCRETE STATES
# ─────────────────────────────────────────────────────────

class PendingState(OrderState):
    """State: Order created, awaiting payment"""
    
    @property
    def name(self) -> str:
        return "pending"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return ['paid', 'cancelled']
    
    def can_pay(self) -> bool:
        return True
    
    def can_ship(self) -> bool:
        return False
    
    def can_cancel(self) -> bool:
        return True
    
    def pay(self, payment_details: Dict) -> None:
        # Process payment
        print(f"[Pending] Processing payment: ${self._order.total}")
        
        if self._process_payment(payment_details):
            self._order.payment_info = payment_details
            self._order.paid_at = datetime.now()
            self._transition_to(PaidState(self._order))
        else:
            self._transition_to(PaymentFailedState(self._order))
    
    def _process_payment(self, details: Dict) -> bool:
        # Integration with payment gateway
        return True  # Simulated success
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidStateTransition("Cannot ship unpaid order")
    
    def cancel(self, reason: str) -> None:
        print(f"[Pending] Cancelling: {reason}")
        self._order.cancellation_reason = reason
        self._order.cancelled_at = datetime.now()
        self._transition_to(CancelledState(self._order))
    
    def refund(self) -> None:
        raise InvalidStateTransition("No payment to refund")


class PaidState(OrderState):
    """State: Payment received, awaiting fulfillment"""
    
    @property
    def name(self) -> str:
        return "paid"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return ['shipped', 'refunded', 'cancelled']
    
    def can_pay(self) -> bool:
        return False
    
    def can_ship(self) -> bool:
        return True
    
    def can_cancel(self) -> bool:
        return True  # With auto-refund
    
    def pay(self, payment_details: Dict) -> None:
        raise InvalidStateTransition("Already paid")
    
    def ship(self, tracking_number: str) -> None:
        print(f"[Paid] Creating shipment: {tracking_number}")
        self._order.tracking_number = tracking_number
        self._order.shipped_at = datetime.now()
        self._transition_to(ShippedState(self._order))
    
    def cancel(self, reason: str) -> None:
        # Auto-refund on cancel
        print(f"[Paid] Auto-refunding on cancel: {reason}")
        self.refund()
        self._order.cancellation_reason = reason
        self._transition_to(CancelledState(self._order))
    
    def refund(self) -> None:
        print(f"[Paid] Processing refund of ${self._order.total}")
        self._order.refunded_at = datetime.now()
        self._order.refund_amount = self._order.total
        self._transition_to(RefundedState(self._order))


class ShippedState(OrderState):
    """State: Order in transit"""
    
    @property
    def name(self) -> str:
        return "shipped"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return ['delivered', 'lost']
    
    def can_pay(self) -> bool:
        return False
    
    def can_ship(self) -> bool:
        return False
    
    def can_cancel(self) -> bool:
        return False  # Too late to cancel
    
    def pay(self, payment_details: Dict) -> None:
        raise InvalidStateTransition("Already paid and shipped")
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidStateTransition("Already shipped")
    
    def cancel(self, reason: str) -> None:
        raise InvalidStateTransition("Cannot cancel shipped order - use return instead")
    
    def refund(self) -> None:
        # Refund after delivery is "return"
        raise InvalidStateTransition("Use return process for delivered items")
    
    def mark_delivered(self) -> None:
        """Extended method for shipped state"""
        self._order.delivered_at = datetime.now()
        self._transition_to(DeliveredState(self._order))


class DeliveredState(OrderState):
    """State: Successfully delivered"""
    
    @property
    def name(self) -> str:
        return "delivered"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return ['returned', 'completed']
    
    def can_pay(self) -> bool:
        return False
    
    def can_ship(self) -> bool:
        return False
    
    def can_cancel(self) -> bool:
        return False
    
    def pay(self, payment_details: Dict) -> None:
        raise InvalidStateTransition("Order completed")
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidStateTransition("Already delivered")
    
    def cancel(self, reason: str) -> None:
        raise InvalidStateTransition("Use return process")
    
    def refund(self) -> None:
        print("[Delivered] Processing return/refund")
        self._transition_to(ReturnedState(self._order))


class CancelledState(OrderState):
    """Terminal state: Order cancelled"""
    
    @property
    def name(self) -> str:
        return "cancelled"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return []  # Terminal
    
    def can_pay(self) -> bool:
        return False
    
    def can_ship(self) -> bool:
        return False
    
    def can_cancel(self) -> bool:
        return False
    
    def pay(self, payment_details: Dict) -> None:
        raise InvalidStateTransition("Order is cancelled")
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidStateTransition("Order is cancelled")
    
    def cancel(self, reason: str) -> None:
        raise InvalidStateTransition("Already cancelled")
    
    def refund(self) -> None:
        raise InvalidStateTransition("Already handled during cancellation")


class RefundedState(OrderState):
    """Terminal state: Payment refunded"""
    
    @property
    def name(self) -> str:
        return "refunded"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return []
    
    def can_pay(self) -> bool:
        return False
    
    def can_ship(self) -> bool:
        return False
    
    def can_cancel(self) -> bool:
        return False
    
    def pay(self, payment_details: Dict) -> None:
        raise InvalidStateTransition("Order refunded")
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidStateTransition("Order refunded")
    
    def cancel(self, reason: str) -> None:
        raise InvalidStateTransition("Order refunded")
    
    def refund(self) -> None:
        raise InvalidStateTransition("Already refunded")


class PaymentFailedState(OrderState):
    """State: Payment attempt failed, can retry"""
    
    @property
    def name(self) -> str:
        return "payment_failed"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return ['pending', 'cancelled']  # Can retry or give up
    
    def can_pay(self) -> bool:
        return True  # Can retry
    
    def can_ship(self) -> bool:
        return False
    
    def can_cancel(self) -> bool:
        return True
    
    def pay(self, payment_details: Dict) -> None:
        # Retry payment
        print("[PaymentFailed] Retrying payment...")
        self._transition_to(PendingState(self._order))
        self._order.pay(payment_details)  # Delegate to new state
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidStateTransition("Payment failed - cannot ship")
    
    def cancel(self, reason: str) -> None:
        self._transition_to(CancelledState(self._order))
    
    def refund(self) -> None:
        raise InvalidStateTransition("No payment was made")


class ReturnedState(OrderState):
    """State: Items returned by customer"""
    
    @property
    def name(self) -> str:
        return "returned"
    
    @property
    def allowed_transitions(self) -> List[str]:
        return ['refunded', 'completed']
    
    def can_pay(self) -> bool:
        return False
    
    def can_ship(self) -> bool:
        return False
    
    def can_cancel(self) -> bool:
        return False
    
    def pay(self, payment_details: Dict) -> None:
        raise InvalidStateTransition("Order returned")
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidStateTransition("Order returned")
    
    def cancel(self, reason: str) -> None:
        raise InvalidStateTransition("Order returned")
    
    def refund(self) -> None:
        # Process refund for returned items
        print("[Returned] Refunding for returned items")
        self._transition_to(RefundedState(self._order))


# ─────────────────────────────────────────────────────────
# CONTEXT: Order (uses State)
# ─────────────────────────────────────────────────────────

class InvalidStateTransition(Exception):
    pass


class Order:
    """
    Context: Maintains state and delegates behavior to current state object.
    
    External code interacts with Order, not individual states directly.
    """
    
    # State registry for reconstruction
    STATE_MAP = {
        'pending': PendingState,
        'paid': PaidState,
        'shipped': ShippedState,
        'delivered': DeliveredState,
        'cancelled': CancelledState,
        'refunded': RefundedState,
        'payment_failed': PaymentFailedState,
        'returned': ReturnedState,
    }
    
    def __init__(self, order_id: str, total: float):
        self.id = order_id
        self.total = total
        self._state: OrderState = PendingState(self)
        self.state_history: List[Dict] = []
        
        # Additional fields managed by states
        self.payment_info: Optional[Dict] = None
        self.tracking_number: Optional[str] = None
        self.paid_at: Optional[datetime] = None
        self.shipped_at: Optional[datetime] = None
        self.delivered_at: Optional[datetime] = None
        self.cancelled_at: Optional[datetime] = None
        self.refunded_at: Optional[datetime] = None
        self.refund_amount: Optional[float] = None
        self.cancellation_reason: Optional[str] = None
    
    @property
    def state(self) -> OrderState:
        return self._state
    
    @state.setter
    def state(self, state_name: str):
        """Restore state from database (used by ORM)"""
        state_class = self.STATE_MAP.get(state_name, PendingState)
        self._state = state_class(self)
    
    # Delegate all operations to current state
    def pay(self, payment_details: Dict) -> None:
        self._state.pay(payment_details)
    
    def ship(self, tracking_number: str) -> None:
        self._state.ship(tracking_number)
    
    def cancel(self, reason: str) -> None:
        self._state.cancel(reason)
    
    def refund(self) -> None:
        self._state.refund()
    
    def mark_delivered(self) -> None:
        """Special method that only works in ShippedState"""
        if hasattr(self._state, 'mark_delivered'):
            self._state.mark_delivered()
        else:
            raise InvalidStateTransition("Not in shipped state")
    
    # State queries
    def can_pay(self) -> bool:
        return self._state.can_pay()
    
    def can_ship(self) -> bool:
        return self._state.can_ship()
    
    def can_cancel(self) -> bool:
        return self._state.can_cancel()
    
    def get_allowed_actions(self) -> List[str]:
        """UI helper: what actions are available?"""
        actions = []
        if self.can_pay():
            actions.append('pay')
        if self.can_ship():
            actions.append('ship')
        if self.can_cancel():
            actions.append('cancel')
        if self._state.name == 'shipped':
            actions.append('mark_delivered')
        return actions
    
    def to_dict(self) -> Dict:
        """Serialize for API response"""
        return {
            'id': self.id,
            'state': self._state.name,
            'total': self.total,
            'allowed_actions': self.get_allowed_actions(),
            'history': self.state_history,
            'timestamps': {
                'paid': self.paid_at,
                'shipped': self.shipped_at,
                'delivered': self.delivered_at,
                'cancelled': self.cancelled_at,
                'refunded': self.refunded_at
            }
        }


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: State-Preserving Model
# ─────────────────────────────────────────────────────────

from django.db import models


class OrderModel(models.Model):
    """Django ORM model that preserves state machine"""
    ORDER_STATES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
        ('payment_failed', 'Payment Failed'),
        ('returned', 'Returned'),
    ]
    
    id = models.CharField(max_length=50, primary_key=True)
    state = models.CharField(max_length=20, choices=ORDER_STATES, default='pending')
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Timestamps
    paid_at = models.DateTimeField(null=True, blank=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    refunded_at = models.DateTimeField(null=True, blank=True)
    
    # Additional data
    state_history = models.JSONField(default=list)
    payment_info = models.JSONField(null=True, blank=True)
    tracking_number = models.CharField(max_length=50, blank=True)
    cancellation_reason = models.TextField(blank=True)
    
    def to_domain(self) -> Order:
        """Convert to domain object with state machine"""
        order = Order(self.id, float(self.total))
        order.state = self.state  # Restore state
        
        # Restore all fields
        order.payment_info = self.payment_info
        order.tracking_number = self.tracking_number or None
        order.paid_at = self.paid_at
        order.shipped_at = self.shipped_at
        order.delivered_at = self.delivered_at
        order.cancelled_at = self.cancelled_at
        order.refunded_at = self.refunded_at
        order.state_history = self.state_history
        
        return order
    
    def save_from_domain(self, order: Order):
        """Sync domain object back to model"""
        self.state = order.state.name
        self.paid_at = order.paid_at
        self.shipped_at = order.shipped_at
        self.delivered_at = order.delivered_at
        self.cancelled_at = order.cancelled_at
        self.refunded_at = order.refunded_at
        self.state_history = order.state_history
        self.payment_info = order.payment_info
        self.tracking_number = order.tracking_number
        self.save()


class OrderService:
    """Service layer using state pattern"""
    
    def process_payment(self, order_id: str, payment_details: Dict) -> Order:
        model = OrderModel.objects.get(id=order_id)
        order = model.to_domain()
        
        order.pay(payment_details)
        
        model.save_from_domain(order)
        return order
    
    def get_order_status(self, order_id: str) -> Dict:
        model = OrderModel.objects.get(id=order_id)
        order = model.to_domain()
        return order.to_dict()


# Usage
if __name__ == "__main__":
    print("STATE PATTERN DEMONSTRATION")
    print("=" * 60)
    
    order = Order("ORD-12345", 299.99)
    print(f"Initial state: {order.state.name}")
    print(f"Allowed actions: {order.get_allowed_actions()}")
    
    # Pay
    order.pay({'card_token': 'tok_visa', 'last4': '4242'})
    print(f"\nAfter payment: {order.state.name}")
    print(f"Allowed actions: {order.get_allowed_actions()}")
    
    # Try invalid transition
    try:
        order.pay({'card_token': 'tok_another'})
    except InvalidStateTransition as e:
        print(f"\nExpected error: {e}")
    
    # Ship
    order.ship('1Z999AA1234567890')
    print(f"\nAfter shipping: {order.state.name}")
    
    # Deliver
    order.mark_delivered()
    print(f"\nAfter delivery: {order.state.name}")
    
    print(f"\nState history:")
    for transition in order.state_history:
        print(f"  {transition['from']} → {transition['to']} at {transition['at']}")
```

---

## 13. Command Pattern
**Intent:** Encapsulate a request as an object; parameterize clients with queues, logs, and undoable operations.

### Implementation: Task Queue with Undo

```python
# commands/command_pattern.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
import json
import uuid


# ─────────────────────────────────────────────────────────
# COMMAND INTERFACE
# ─────────────────────────────────────────────────────────

class Command(ABC):
    """
    Command: Encapsulates request as object.
    
    All commands support execute and undo.
    """
    
    def __init__(self):
        self.id = str(uuid.uuid4())[:8]
        self.executed_at: Optional[datetime] = None
        self.undone_at: Optional[datetime] = None
        self.result: Any = None
        self.error: Optional[str] = None
    
    @abstractmethod
    def execute(self) -> Any:
        """Execute the command"""
        pass
    
    @abstractmethod
    def undo(self) -> None:
        """Reverse the command effects"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Detailed description"""
        pass
    
    def can_undo(self) -> bool:
        """Check if undo is supported and safe"""
        return self.executed_at is not None and self.undone_at is None


# ─────────────────────────────────────────────────────────
# CONCRETE COMMANDS
# ─────────────────────────────────────────────────────────

class CreateUserCommand(Command):
    """Command: Create new user with undo (soft delete)"""
    
    def __init__(self, username: str, email: str, 
                 user_repository: 'UserRepository'):
        super().__init__()
        self.username = username
        self.email = email
        self._repo = user_repository
        self._created_user_id: Optional[str] = None
    
    @property
    def name(self) -> str:
        return "create_user"
    
    @property
    def description(self) -> str:
        return f"Create user {self.username} ({self.email})"
    
    def execute(self) -> Any:
        user = self._repo.create({
            'username': self.username,
            'email': self.email,
            'is_active': True,
            'created_by_command': self.id
        })
        self._created_user_id = user['id']
        self.executed_at = datetime.now()
        self.result = user
        return user
    
    def undo(self) -> None:
        if not self._created_user_id:
            raise ValueError("Cannot undo - user was never created")
        
        # Soft delete instead of hard delete for safety
        self._repo.soft_delete(self._created_user_id, {
            'deleted_by_command': self.id,
            'deleted_at': datetime.now().isoformat()
        })
        self.undone_at = datetime.now()


class TransferFundsCommand(Command):
    """Command: Transfer money between accounts (transactional)"""
    
    def __init__(self, from_account: str, to_account: str, 
                 amount: float, account_service: 'AccountService'):
        super().__init__()
        self.from_account = from_account
        self.to_account = to_account
        self.amount = amount
        self._service = account_service
        self._transaction_id: Optional[str] = None
    
    @property
    def name(self) -> str:
        return "transfer_funds"
    
    @property
    def description(self) -> str:
        return f"Transfer ${self.amount} from {self.from_account} to {self.to_account}"
    
    def execute(self) -> Any:
        # Validate
        balance = self._service.get_balance(self.from_account)
        if balance < self.amount:
            raise InsufficientFunds(f"Balance {balance} < {self.amount}")
        
        # Execute transfer
        self._transaction_id = self._service.transfer(
            self.from_account, 
            self.to_account, 
            self.amount,
            metadata={'command_id': self.id}
        )
        
        self.executed_at = datetime.now()
        self.result = {'transaction_id': self._transaction_id}
        return self.result
    
    def undo(self) -> None:
        # Reverse transfer
        self._service.transfer(
            self.to_account,  # Reverse direction
            self.from_account,
            self.amount,
            metadata={
                'command_id': self.id,
                'reverses_transaction': self._transaction_id
            }
        )
        self.undone_at = datetime.now()


class BulkUpdateCommand(Command):
    """Command: Update multiple records with batch undo"""
    
    def __init__(self, model_class: str, filters: Dict, 
                 updates: Dict, repository: 'Repository'):
        super().__init__()
        self.model_class = model_class
        self.filters = filters
        self.updates = updates
        self._repo = repository
        self._previous_states: List[Dict] = []
    
    @property
    def name(self) -> str:
        return "bulk_update"
    
    @property
    def description(self) -> str:
        return f"Update {self.model_class} where {self.filters} with {self.updates}"
    
    def execute(self) -> Any:
        # Save current states before update
        affected = self._repo.find(self.filters)
        self._previous_states = [
            {'id': record['id'], 'data': record.copy()} 
            for record in affected
        ]
        
        # Perform update
        count = self._repo.update_many(self.filters, self.updates)
        
        self.executed_at = datetime.now()
        self.result = {'updated_count': count}
        return self.result
    
    def undo(self) -> None:
        # Restore previous states
        for state in self._previous_states:
            self._repo.update(state['id'], state['data'])
        self.undone_at = datetime.now()


class CompositeCommand(Command):
    """Command: Execute multiple commands as transaction"""
    
    def __init__(self, commands: List[Command], 
                 stop_on_error: bool = True):
        super().__init__()
        self._commands = commands
        self._stop_on_error = stop_on_error
        self._executed_commands: List[Command] = []
    
    @property
    def name(self) -> str:
        return f"composite({len(self._commands)} commands)"
    
    @property
    def description(self) -> str:
        return ";\n".join(cmd.description for cmd in self._commands)
    
    def execute(self) -> Any:
        results = []
        
        try:
            for cmd in self._commands:
                result = cmd.execute()
                self._executed_commands.append(cmd)
                results.append(result)
                
        except Exception as e:
            if self._stop_on_error:
                # Rollback completed commands
                self.rollback_partial()
                raise CompositeCommandError(f"Failed at {cmd.name}: {e}")
            else:
                self.error = str(e)
        
        self.executed_at = datetime.now()
        self.result = results
        return results
    
    def rollback_partial(self):
        """Undo commands that succeeded before failure"""
        for cmd in reversed(self._executed_commands):
            try:
                cmd.undo()
            except Exception as e:
                print(f"Rollback failed for {cmd.name}: {e}")
    
    def undo(self) -> None:
        # Undo in reverse order
        for cmd in reversed(self._executed_commands):
            cmd.undo()
        self.undone_at = datetime.now()


# ─────────────────────────────────────────────────────────
# INVOKER: Command Queue & History
# ─────────────────────────────────────────────────────────

class CommandManager:
    """
    Invoker: Manages command execution, history, and undo/redo.
    
    Supports:
    - Immediate execution
    - Queued/batch execution
    - Persistent history
    - Macro recording
    """
    
    def __init__(self, max_history: int = 100):
        self._history: List[Command] = []
        self._redo_stack: List[Command] = []
        self._queue: List[Command] = []
        self._max_history = max_history
        self._recording: Optional[List[Command]] = None
    
    def execute(self, command: Command) -> Any:
        """
        Execute command immediately and record in history.
        """
        try:
            result = command.execute()
            self._add_to_history(command)
            self._redo_stack.clear()  # Clear redo on new action
            return result
        except Exception as e:
            command.error = str(e)
            raise
    
    def _add_to_history(self, command: Command):
        """Add to history with size limit"""
        self._history.append(command)
        if len(self._history) > self._max_history:
            self._history.pop(0)
    
    def undo(self) -> Optional[Command]:
        """
        Undo last executed command.
        Returns the undone command or None if nothing to undo.
        """
        if not self._history:
            return None
        
        command = self._history.pop()
        command.undo()
        self._redo_stack.append(command)
        return command
    
    def redo(self) -> Optional[Command]:
        """Redo previously undone command"""
        if not self._redo_stack:
            return None
        
        command = self._redo_stack.pop()
        # Re-execute (not restore state)
        command.execute()
        self._history.append(command)
        return command
    
    def undo_multiple(self, count: int) -> List[Command]:
        """Undo multiple commands in sequence"""
        undone = []
        for _ in range(count):
            cmd = self.undo()
            if cmd:
                undone.append(cmd)
            else:
                break
        return undone
    
    def queue(self, command: Command) -> None:
        """Add to queue for batch execution"""
        self._queue.append(command)
    
    def execute_queue(self) -> List[Any]:
        """Execute all queued commands as composite"""
        if not self._queue:
            return []
        
        composite = CompositeCommand(self._queue.copy())
        self._queue.clear()
        return self.execute(composite)
    
    def start_recording(self) -> None:
        """Start recording commands for macro"""
        self._recording = []
    
    def stop_recording(self) -> Optional[CompositeCommand]:
        """Stop recording and return macro command"""
        if not self._recording:
            return None
        
        macro = CompositeCommand(self._recording.copy())
        self._recording = None
        return macro
    
    def get_history(self) -> List[Dict]:
        """Get execution history for display"""
        return [
            {
                'id': cmd.id,
                'name': cmd.name,
                'description': cmd.description,
                'executed_at': cmd.executed_at,
                'can_undo': cmd.can_undo(),
                'error': cmd.error
            }
            for cmd in reversed(self._history)
        ]
    
    def persist_history(self, filepath: str) -> None:
        """Save history to disk for audit"""
        with open(filepath, 'w') as f:
            json.dump(self.get_history(), f, indent=2, default=str)


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Celery Task Commands
# ─────────────────────────────────────────────────────────

from celery import shared_task, chain, group


@shared_task(bind=True, max_retries=3)
def execute_command_task(self, command_data: Dict):
    """
    Celery task that executes commands asynchronously.
    
    Supports retry, chaining, and result persistence.
    """
    command_type = command_data['type']
    
    try:
        # Reconstruct command from data
        command = deserialize_command(command_data)
        result = command.execute()
        
        # Persist result
        CommandResult.objects.create(
            command_id=command.id,
            command_type=command_type,
            result=result,
            status='completed'
        )
        
        return {'command_id': command.id, 'status': 'success', 'result': result}
        
    except Exception as exc:
        if self.request.retries < self.max_retries:
            raise self.retry(exc=exc, countdown=60)
        
        CommandResult.objects.create(
            command_id=command_data.get('id', 'unknown'),
            command_type=command_type,
            error=str(exc),
            status='failed'
        )
        raise


class AsyncCommandManager(CommandManager):
    """Command manager with async execution support"""
    
    def execute_async(self, command: Command) -> str:
        """Queue command for async execution"""
        task = execute_command_task.delay(command.to_dict())
        return task.id
    
    def execute_chain(self, commands: List[Command]) -> str:
        """Execute commands in sequence, stop on failure"""
        tasks = [execute_command_task.s(cmd.to_dict()) for cmd in commands]
        chain_result = chain(*tasks)()
        return chain_result.id
    
    def execute_parallel(self, commands: List[Command]) -> str:
        """Execute commands in parallel"""
        tasks = group(
            execute_command_task.s(cmd.to_dict()) 
            for cmd in commands
        )
        result = tasks.apply_async()
        return result.id


# Django model for command persistence
from django.db import models


class CommandLog(models.Model):
    """Audit log of all commands"""
    command_id = models.CharField(max_length=50, unique=True)
    command_type = models.CharField(max_length=50)
    description = models.TextField()
    executed_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    executed_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('undone', 'Undone'),
    ])
    input_data = models.JSONField()
    result_data = models.JSONField(null=True, blank=True)
    undo_data = models.JSONField(null=True, blank=True)  # Data needed for undo
    
    class Meta:
        indexes = [
            models.Index(fields=['command_type', 'executed_at']),
            models.Index(fields=['executed_by', 'status']),
        ]


# Usage
if __name__ == "__main__":
    print("COMMAND PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Mock repositories
    class MockRepo:
        def create(self, data):
            data['id'] = f"USER-{uuid.uuid4().hex[:6]}"
            print(f"[Repo] Created: {data}")
            return data
        def soft_delete(self, id, meta):
            print(f"[Repo] Soft deleted {id}")
    
    class MockAccountService:
        def get_balance(self, account):
            return 1000.0
        def transfer(self, from_acc, to_acc, amount, metadata):
            print(f"[Account] Transferred ${amount}: {from_acc} → {to_acc}")
            return f"TXN-{uuid.uuid4().hex[:8]}"
    
    # Setup
    manager = CommandManager()
    user_repo = MockRepo()
    account_service = MockAccountService()
    
    # Execute commands
    print("\n--- Creating Users ---")
    cmd1 = CreateUserCommand("alice", "alice@example.com", user_repo)
    result1 = manager.execute(cmd1)
    print(f"Created: {result1['id']}")
    
    cmd2 = CreateUserCommand("bob", "bob@example.com", user_repo)
    manager.execute(cmd2)
    
    # Undo
    print("\n--- Undo Last Command ---")
    undone = manager.undo()
    print(f"Undone: {undone.description if undone else 'None'}")
    
    # Transfer with undo
    print("\n--- Transfer Funds ---")
    transfer = TransferFundsCommand("ACC-001", "ACC-002", 100.0, account_service)
    manager.execute(transfer)
    
    print("\n--- Undo Transfer ---")
    manager.undo()
    print("Transfer reversed")
    
    # Composite command
    print("\n--- Composite Command ---")
    composite = CompositeCommand([
        CreateUserCommand("charlie", "charlie@example.com", user_repo),
        CreateUserCommand("dave", "dave@example.com", user_repo),
    ])
    manager.execute(composite)
    print(f"History: {len(manager.get_history())} commands")
```

---

## 14. Template Method Pattern
**Intent:** Define skeleton of algorithm in base class; subclasses override specific steps.

### Template Method vs Strategy vs Hook

| Pattern | Structure | Flexibility | Use Case |
|---------|-----------|-------------|----------|
| **Template Method** | Inheritance, fixed skeleton | Varies specific steps | Algorithm with invariant structure |
| **Strategy** | Composition, whole algorithm | Varies entire algorithm | Interchangeable algorithms |
| **Hook** | Single extension point | One customization | Single variation point |

### Implementation: Data Processing Pipeline

```python
# template_method/data_pipeline.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Iterator
from dataclasses import dataclass
from datetime import datetime
import json


# ─────────────────────────────────────────────────────────
# ABSTRACT CLASS: Algorithm Skeleton
# ─────────────────────────────────────────────────────────

class DataPipeline(ABC):
    """
    Template Method: Defines data processing algorithm.
    
    Steps: extract → validate → transform → load → cleanup
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.stats = {
            'extracted': 0,
            'valid': 0,
            'transformed': 0,
            'loaded': 0,
            'errors': []
        }
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
    
    # Template Method: The algorithm skeleton
    def process(self) -> Dict:
        """
        Template method: defines the algorithm steps.
        
        DO NOT OVERRIDE in subclasses.
        """
        self.start_time = datetime.now()
        
        try:
            # Step 1: Extract (required)
            raw_data = self._extract()
            self.stats['extracted'] = len(raw_data)
            
            # Step 2: Validate (customizable)
            valid_data = self._validate(raw_data)
            self.stats['valid'] = len(valid_data)
            
            # Step 3: Transform (customizable)
            transformed_data = self._transform(valid_data)
            self.stats['transformed'] = len(transformed_data)
            
            # Step 4: Load (required)
            self._load(transformed_data)
            self.stats['loaded'] = len(transformed_data)
            
            # Step 5: Cleanup (optional hook)
            self._cleanup()
            
            return {
                'success': True,
                'stats': self.stats,
                'duration': self._get_duration()
            }
            
        except Exception as e:
            self.stats['errors'].append(str(e))
            self._on_error(e)
            return {
                'success': False,
                'error': str(e),
                'stats': self.stats
            }
        finally:
            self.end_time = datetime.now()
    
    # Abstract Methods: Must implement
    @abstractmethod
    def _extract(self) -> List[Dict]:
        """Extract raw data from source"""
        pass
    
    @abstractmethod
    def _load(self, data: List[Dict]) -> None:
        """Load processed data to destination"""
        pass
    
    # Hook Methods: Can override, have default implementation
    def _validate(self, data: List[Dict]) -> List[Dict]:
        """
        Hook: Default validation (pass-through).
        Subclasses can override for custom validation.
        """
        return data
    
    def _transform(self, data: List[Dict]) -> List[Dict]:
        """
        Hook: Default transformation (identity).
        Subclasses can override for custom transformation.
        """
        return data
    
    def _cleanup(self) -> None:
        """Hook: Optional cleanup after processing"""
        pass
    
    def _on_error(self, error: Exception) -> None:
        """Hook: Error handling"""
        print(f"[Pipeline] Error: {error}")
    
    def _get_duration(self) -> float:
        """Helper method"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0


# ─────────────────────────────────────────────────────────
# CONCRETE IMPLEMENTATIONS
# ─────────────────────────────────────────────────────────

class CSVToDatabasePipeline(DataPipeline):
    """
    Concrete: CSV file → Database.
    
    Overrides extract, load, and validation.
    """
    
    def _extract(self) -> List[Dict]:
        """Implement CSV extraction"""
        import csv
        filepath = self.config['source_file']
        
        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)
            return list(reader)
    
    def _validate(self, data: List[Dict]) -> List[Dict]:
        """Override: CSV-specific validation"""
        valid = []
        required_fields = self.config.get('required_fields', [])
        
        for row in data:
            errors = []
            for field in required_fields:
                if not row.get(field):
                    errors.append(f"Missing {field}")
            
            if errors:
                self.stats['errors'].append(f"Row {row}: {errors}")
            else:
                valid.append(row)
        
        return valid
    
    def _transform(self, data: List[Dict]) -> List[Dict]:
        """Override: Type conversion"""
        transformed = []
        type_mapping = self.config.get('type_mapping', {})
        
        for row in data:
            new_row = {}
            for key, value in row.items():
                if key in type_mapping:
                    try:
                        if type_mapping[key] == 'int':
                            value = int(value)
                        elif type_mapping[key] == 'float':
                            value = float(value)
                        elif type_mapping[key] == 'date':
                            from datetime import datetime
                            value = datetime.strptime(value, '%Y-%m-%d')
                    except (ValueError, TypeError):
                        pass  # Keep original on error
                new_row[key] = value
            transformed.append(new_row)
        
        return transformed
    
    def _load(self, data: List[Dict]) -> None:
        """Implement database loading"""
        from django.db import connection
        
        table = self.config['destination_table']
        columns = list(data[0].keys()) if data else []
        
        with connection.cursor() as cursor:
            for row in data:
                placeholders = ', '.join(['%s'] * len(columns))
                sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
                cursor.execute(sql, [row.get(c) for c in columns])


class APIToWarehousePipeline(DataPipeline):
    """
    Concrete: REST API → Data Warehouse.
    
    Different extraction, same loading concept.
    """
    
    def _extract(self) -> List[Dict]:
        """Implement API extraction with pagination"""
        import requests
        
        url = self.config['api_endpoint']
        headers = self.config.get('headers', {})
        all_data = []
        
        while url:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            batch = response.json()
            
            all_data.extend(batch.get('results', batch))
            
            # Pagination
            url = batch.get('next')
            if url and self.config.get('max_pages'):
                if len(all_data) >= self.config['max_pages'] * 100:
                    break
        
        return all_data
    
    def _validate(self, data: List[Dict]) -> List[Dict]:
        """API-specific validation"""
        # API data often cleaner, lighter validation
        schema = self.config.get('json_schema')
        if schema:
            # JSON Schema validation
            import jsonschema
            valid = []
            for item in data:
                try:
                    jsonschema.validate(item, schema)
                    valid.append(item)
                except jsonschema.ValidationError as e:
                    self.stats['errors'].append(f"Schema error: {e}")
            return valid
        return data
    
    def _transform(self, data: List[Dict]) -> List[Dict]:
        """Flatten nested API structures"""
        flattened = []
        for item in data:
            flat = self._flatten_dict(item)
            flattened.append(flat)
        return flattened
    
    def _flatten_dict(self, d: Dict, parent_key: str = '', sep: str = '_') -> Dict:
        """Helper: Flatten nested dictionaries"""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep).items())
            else:
                items.append((new_key, v))
        return dict(items)
    
    def _load(self, data: List[Dict]) -> None:
        """Load to data warehouse (BigQuery, Redshift, etc.)"""
        # Implementation depends on warehouse type
        warehouse_type = self.config.get('warehouse', 'bigquery')
        
        if warehouse_type == 'bigquery':
            self._load_bigquery(data)
        elif warehouse_type == 'snowflake':
            self._load_snowflake(data)
    
    def _load_bigquery(self, data: List[Dict]):
        from google.cloud import bigquery
        client = bigquery.Client()
        table_ref = self.config['destination_table']
        
        errors = client.insert_rows_json(table_ref, data)
        if errors:
            raise Exception(f"BigQuery errors: {errors}")
    
    def _cleanup(self) -> None:
        """Override: Archive processed API data"""
        if self.config.get('archive_bucket'):
            print(f"[Pipeline] Archiving to {self.config['archive_bucket']}")


class StreamingPipeline(DataPipeline):
    """
    Concrete: Real-time stream processing.
    
    Overrides entire structure for streaming (generator-based).
    """
    
    def process(self) -> Dict:
        """
        Override template method for streaming (different structure).
        
        This is rare - usually better to use Strategy pattern
        if algorithm structure differs significantly.
        """
        self.start_time = datetime.now()
        processed = 0
        
        try:
            for record in self._extract_stream():
                if self._validate_single(record):
                    transformed = self._transform_single(record)
                    self._load_single(transformed)
                    processed += 1
            
            return {
                'success': True,
                'processed': processed,
                'duration': self._get_duration()
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _extract_stream(self) -> Iterator[Dict]:
        """Stream extraction"""
        import kafka
        consumer = kafka.KafkaConsumer(self.config['topic'])
        for message in consumer:
            yield json.loads(message.value)
    
    def _validate_single(self, record: Dict) -> bool:
        """Single record validation"""
        return True
    
    def _transform_single(self, record: Dict) -> Dict:
        """Single record transformation"""
        return record
    
    def _load_single(self, record: Dict) -> None:
        """Single record loading"""
        pass
    
    # Required abstract methods (not used in overridden process)
    def _extract(self) -> List[Dict]: pass
    def _load(self, data: List[Dict]) -> None: pass


# ─────────────────────────────────────────────────────────
# HOOK-ONLY EXTENSION: Mixin Pattern
# ─────────────────────────────────────────────────────────

class AuditedPipelineMixin:
    """
    Mixin: Adds audit logging via hooks.
    
    Can be combined with any pipeline via multiple inheritance.
    """
    
    def _on_error(self, error: Exception) -> None:
        super()._on_error(error)
        self._log_audit('ERROR', str(error))
    
    def _cleanup(self) -> None:
        super()._cleanup()
        self._log_audit('COMPLETE', f"Stats: {self.stats}")
    
    def _log_audit(self, level: str, message: str):
        print(f"[AUDIT] {level}: {message}")


class MetricsPipelineMixin:
    """Mixin: Adds metrics collection"""
    
    def __init__(self, config):
        super().__init__(config)
        self.metrics = []
    
    def _transform(self, data):
        start = datetime.now()
        result = super()._transform(data)
        duration = (datetime.now() - start).total_seconds()
        self.metrics.append({'stage': 'transform', 'duration': duration})
        return result


# Combined pipeline with mixins
class AuditedCSVPipeline(AuditedPipelineMixin, CSVToDatabasePipeline):
    """CSV pipeline with audit logging"""
    pass


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Management Command
# ─────────────────────────────────────────────────────────

from django.core.management.base import BaseCommand


class PipelineCommand(BaseCommand):
    """Generic management command for any pipeline"""
    
    def add_arguments(self, parser):
        parser.add_argument('pipeline_class', type=str)
        parser.add_argument('--config', type=str, required=True)
    
    def handle(self, *args, **options):
        # Dynamic pipeline loading
        module_path, class_name = options['pipeline_class'].rsplit('.', 1)
        module = __import__(module_path, fromlist=[class_name])
        PipelineClass = getattr(module, class_name)
        
        config = json.loads(options['config'])
        pipeline = PipelineClass(config)
        
        result = pipeline.process()
        
        if result['success']:
            self.stdout.write(self.style.SUCCESS(f"Pipeline completed: {result}"))
        else:
            self.stdout.write(self.style.ERROR(f"Pipeline failed: {result}"))


# Usage
if __name__ == "__main__":
    print("TEMPLATE METHOD PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Create sample CSV
    import tempfile, os
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
        f.write("name,age,email\n")
        f.write("Alice,30,alice@example.com\n")
        f.write("Bob,25,bob@example.com\n")
        f.write("Charlie,,charlie@example.com\n")  # Missing age
        csv_path = f.name
    
    # Run pipeline
    pipeline = CSVToDatabasePipeline({
        'source_file': csv_path,
        'destination_table': 'users',
        'required_fields': ['name', 'email'],
        'type_mapping': {'age': 'int'}
    })
    
    result = pipeline.process()
    print(f"\nResult: {result}")
    
    # Cleanup
    os.unlink(csv_path)
```

---

## 15. Iterator Pattern
**Intent:** Provide sequential access to elements without exposing underlying representation.

### Implementation: Custom Collections & Generators

```python
# iterators/custom_iterators.py
from typing import Iterator, Iterable, List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from collections.abc import Iterator as IteratorABC, Iterable as IterableABC
import heapq


# ─────────────────────────────────────────────────────────
# CUSTOM ITERATOR: Database Result Set
# ─────────────────────────────────────────────────────────

class QueryResultIterator(IteratorABC):
    """
    Iterator: Lazy loading of large query results.
    
    Fetches batches from database, yields one at a time.
    """
    
    def __init__(self, queryset, batch_size: int = 100):
        self.queryset = queryset
        self.batch_size = batch_size
        self._buffer: List[Any] = []
        self._exhausted = False
        self._position = 0
        self._total_yielded = 0
    
    def __iter__(self) -> Iterator[Any]:
        return self
    
    def __next__(self) -> Any:
        # Refill buffer if empty
        if not self._buffer and not self._exhausted:
            self._fetch_next_batch()
        
        if not self._buffer:
            raise StopIteration
        
        self._total_yielded += 1
        return self._buffer.pop(0)
    
    def _fetch_next_batch(self):
        """Fetch next batch from database"""
        offset = self._position * self.batch_size
        batch = list(self.queryset[offset:offset + self.batch_size])
        
        if len(batch) < self.batch_size:
            self._exhausted = True
        
        self._buffer = batch
        self._position += 1
    
    def __len__(self) -> int:
        """Return total count (may query database)"""
        return self.queryset.count()
    
    def get_progress(self) -> Dict:
        """Progress tracking for long operations"""
        total = len(self)
        return {
            'processed': self._total_yielded,
            'total': total,
            'percent': (self._total_yielded / total * 100) if total else 0
        }


# ─────────────────────────────────────────────────────────
# ITERABLE COLLECTION: Tree Traversal
# ─────────────────────────────────────────────────────────

class TreeNode:
    """Node in a tree structure"""
    
    def __init__(self, value: Any, children: List['TreeNode'] = None):
        self.value = value
        self.children = children or []
    
    def __repr__(self):
        return f"TreeNode({self.value})"


class TreeTraversal(IterableABC):
    """
    Iterable: Multiple traversal strategies for tree.
    
    Supports: Depth-first (pre/post-order), Breadth-first, Level-order
    """
    
    def __init__(self, root: TreeNode, strategy: str = 'dfs'):
        self.root = root
        self.strategy = strategy
    
    def __iter__(self) -> Iterator[TreeNode]:
        """Return appropriate iterator based on strategy"""
        if self.strategy == 'dfs':
            return self._dfs_iterator(self.root)
        elif self.strategy == 'dfs_post':
            return self._dfs_post_iterator(self.root)
        elif self.strategy == 'bfs':
            return self._bfs_iterator(self.root)
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")
    
    def _dfs_iterator(self, node: TreeNode) -> Iterator[TreeNode]:
        """Depth-first pre-order generator"""
        yield node
        for child in node.children:
            yield from self._dfs_iterator(child)
    
    def _dfs_post_iterator(self, node: TreeNode) -> Iterator[TreeNode]:
        """Depth-first post-order generator"""
        for child in node.children:
            yield from self._dfs_post_iterator(child)
        yield node
    
    def _bfs_iterator(self, node: TreeNode) -> Iterator[TreeNode]:
        """Breadth-first generator"""
        from collections import deque
        queue = deque([node])
        
        while queue:
            current = queue.popleft()
            yield current
            queue.extend(current.children)
    
    def with_strategy(self, strategy: str) -> 'TreeTraversal':
        """Fluent interface to change strategy"""
        return TreeTraversal(self.root, strategy)


# ─────────────────────────────────────────────────────────
# ADVANCED: Merged Iterator (K-way merge)
# ─────────────────────────────────────────────────────────

class MergedIterator(IteratorABC):
    """
    Iterator: Merge multiple sorted iterators.
    
    Useful for merging sorted database results or log files.
    """
    
    def __init__(self, iterators: List[Iterator], key: Callable = None):
        self.iterators = iterators
        self.key = key or (lambda x: x)
        self._heap = []
        self._counter = 0  # Tie-breaker for heapq
        
        # Initialize heap with first item from each iterator
        for i, it in enumerate(iterators):
            try:
                first = next(it)
                # Heap item: (sort_key, tie_breaker, iterator_index, item, iterator)
                heapq.heappush(self._heap, (
                    self.key(first), 
                    self._counter, 
                    i, 
                    first, 
                    it
                ))
                self._counter += 1
            except StopIteration:
                pass
    
    def __iter__(self) -> Iterator:
        return self
    
    def __next__(self):
        if not self._heap:
            raise StopIteration
        
        # Get smallest item
        sort_key, tie_breaker, idx, item, iterator = heapq.heappop(self._heap)
        
        # Replenish from same iterator
        try:
            next_item = next(iterator)
            heapq.heappush(self._heap, (
                self.key(next_item),
                self._counter,
                idx,
                next_item,
                iterator
            ))
            self._counter += 1
        except StopIteration:
            pass  # Iterator exhausted
        
        return item


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: QuerySet Enhancements
# ─────────────────────────────────────────────────────────

from django.db import models


class OptimizedQuerySet(models.QuerySet):
    """
    Custom QuerySet with advanced iteration patterns.
    """
    
    def iterator_chunked(self, chunk_size: int = 1000):
        """
        Memory-efficient iteration for large tables.
        Uses server-side cursor where possible.
        """
        return QueryResultIterator(self, chunk_size)
    
    def iterator_window(self, window_size: int = 1000):
        """
        Windowed iteration for very large tables.
        Uses primary key range instead of OFFSET.
        """
        model = self.model
        pk_field = model._meta.pk.name
        
        last_pk = None
        while True:
            qs = self.order_by(pk_field)
            if last_pk:
                qs = qs.filter(**{f"{pk_field}__gt": last_pk})
            
            batch = list(qs[:window_size])
            if not batch:
                break
            
            for obj in batch:
                yield obj
            
            last_pk = getattr(batch[-1], pk_field)
    
    def iterator_parallel(self, num_workers: int = 4):
        """
        Parallel iteration using multiple database connections.
        """
        from concurrent.futures import ProcessPoolExecutor
        import math
        
        total = self.count()
        chunk_size = math.ceil(total / num_workers)
        
        def worker_chunk(start, end):
            return list(self[start:end])
        
        with ProcessPoolExecutor(max_workers=num_workers) as executor:
            futures = []
            for i in range(num_workers):
                start = i * chunk_size
                end = min(start + chunk_size, total)
                futures.append(executor.submit(worker_chunk, start, end))
            
            for future in futures:
                for obj in future.result():
                    yield obj


# Usage
if __name__ == "__main__":
    print("ITERATOR PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Tree traversal
    root = TreeNode("root", [
        TreeNode("child1", [
            TreeNode("grandchild1"),
            TreeNode("grandchild2")
        ]),
        TreeNode("child2", [
            TreeNode("grandchild3")
        ])
    ])
    
    print("\n--- Depth-First ---")
    for node in TreeTraversal(root, 'dfs'):
        print(f"  {node.value}")
    
    print("\n--- Breadth-First ---")
    for node in TreeTraversal(root, 'bfs'):
        print(f"  {node.value}")
    
    # Merged iterator
    print("\n--- Merged Sorted Iterators ---")
    it1 = iter([1, 3, 5, 7])
    it2 = iter([2, 4, 6, 8])
    it3 = iter([0, 9, 10])
    
    merged = MergedIterator([it1, it2, it3])
    print(f"Merged: {list(merged)}")
```

---

# PART V: ARCHITECTURAL PATTERNS
## System-Level Design

---

## 16. Model-View-Template (MVT) / MVC
**Django's Architecture Pattern**

### Implementation: Clean Architecture Layer

```python
# architecture/mvt_clean.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type
from dataclasses import dataclass
from django.http import JsonResponse, HttpResponse
from django.views import View
from django.db import models, transaction


# ─────────────────────────────────────────────────────────
# MODEL LAYER (Data Access + Business Logic)
# ─────────────────────────────────────────────────────────

class DomainModel(ABC):
    """
    Pure domain model independent of Django ORM.
    Contains business logic, validation, invariants.
    """
    
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)
    
    @abstractmethod
    def validate(self) -> List[str]:
        """Return list of validation errors"""
        pass
    
    @abstractmethod
    def to_dict(self) -> Dict:
        pass


class OrderDomain(DomainModel):
    """Domain model with business rules"""
    
    def __init__(self, id: str = None, items: List[Dict] = None, 
                 customer_id: str = None, status: str = 'pending'):
        super().__init__(
            id=id or f"ORD-{uuid.uuid4().hex[:8]}",
            items=items or [],
            customer_id=customer_id,
            status=status,
            created_at=datetime.now()
        )
        self._validate_items()
    
    def _validate_items(self):
        if not self.items:
            raise ValueError("Order must have at least one item")
        
        for item in self.items:
            if item.get('quantity', 0) <= 0:
                raise ValueError(f"Invalid quantity for {item.get('sku')}")
    
    def validate(self) -> List[str]:
        errors = []
        if not self.customer_id:
            errors.append("Customer required")
        if self.total < 0:
            errors.append("Total cannot be negative")
        return errors
    
    @property
    def total(self) -> float:
        return sum(
            item.get('price', 0) * item.get('quantity', 0) 
            for item in self.items
        )
    
    def can_cancel(self) -> bool:
        return self.status in ['pending', 'paid']
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'items': self.items,
            'status': self.status,
            'total': self.total,
            'created_at': self.created_at.isoformat()
        }


class Repository(ABC):
    """Repository pattern for data access abstraction"""
    
    @abstractmethod
    def get(self, id: str) -> Optional[DomainModel]: pass
    
    @abstractmethod
    def save(self, model: DomainModel) -> DomainModel: pass
    
    @abstractmethod
    def delete(self, id: str) -> bool: pass
    
    @abstractmethod
    def list(self, filters: Dict = None) -> List[DomainModel]: pass


class DjangoOrderRepository(Repository):
    """Django ORM implementation of repository"""
    
    def __init__(self, orm_model: Type[models.Model] = None):
        self.orm_model = orm_model or OrderModel
    
    def get(self, id: str) -> Optional[OrderDomain]:
        try:
            orm_obj = self.orm_model.objects.get(pk=id)
            return self._to_domain(orm_obj)
        except self.orm_model.DoesNotExist:
            return None
    
    def save(self, domain: OrderDomain) -> OrderDomain:
        with transaction.atomic():
            orm_obj = self.orm_model.objects.filter(id=domain.id).first()
            
            if orm_obj:
                # Update
                orm_obj.customer_id = domain.customer_id
                orm_obj.status = domain.status
                orm_obj.items = domain.items
            else:
                # Create
                orm_obj = self.orm_model(
                    id=domain.id,
                    customer_id=domain.customer_id,
                    status=domain.status,
                    items=domain.items
                )
            
            orm_obj.save()
            return domain
    
    def delete(self, id: str) -> bool:
        deleted, _ = self.orm_model.objects.filter(id=id).delete()
        return deleted > 0
    
    def list(self, filters: Dict = None) -> List[OrderDomain]:
        qs = self.orm_model.objects.all()
        
        if filters:
            if 'customer_id' in filters:
                qs = qs.filter(customer_id=filters['customer_id'])
            if 'status' in filters:
                qs = qs.filter(status=filters['status'])
        
        return [self._to_domain(obj) for obj in qs]
    
    def _to_domain(self, orm_obj) -> OrderDomain:
        return OrderDomain(
            id=orm_obj.id,
            customer_id=orm_obj.customer_id,
            items=orm_obj.items,
            status=orm_obj.status
        )


# Django ORM model (in models.py)
class OrderModel(models.Model):
    id = models.CharField(max_length=50, primary_key=True)
    customer_id = models.CharField(max_length=50, db_index=True)
    status = models.CharField(max_length=20, db_index=True)
    items = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['customer_id', 'status']),
        ]


# ─────────────────────────────────────────────────────────
# SERVICE LAYER (Business Logic Coordination)
# ─────────────────────────────────────────────────────────

class OrderService:
    """
    Service Layer: Orchestrates domain logic and repositories.
    
    Contains use case implementations, transaction management.
    """
    
    def __init__(self, repository: Repository = None):
        self.repo = repository or DjangoOrderRepository()
        self.event_bus = EventBus()  # From observer pattern
    
    def create_order(self, customer_id: str, items: List[Dict]) -> Dict:
        """
        Use Case: Create new order.
        
        Coordinates: validation, persistence, event publication.
        """
        # Domain logic
        order = OrderDomain(
            customer_id=customer_id,
            items=items
        )
        
        # Validation
        errors = order.validate()
        if errors:
            return {'success': False, 'errors': errors}
        
        # Persistence
        saved = self.repo.save(order)
        
        # Side effects
        self.event_bus.publish(OrderCreatedEvent(
            order_id=saved.id,
            customer_id=customer_id,
            items=items,
            total=saved.total
        ))
        
        return {
            'success': True,
            'order': saved.to_dict()
        }
    
    def cancel_order(self, order_id: str, reason: str) -> Dict:
        """
        Use Case: Cancel existing order.
        
        Includes business rule checking.
        """
        order = self.repo.get(order_id)
        if not order:
            return {'success': False, 'error': 'Order not found'}
        
        if not order.can_cancel():
            return {
                'success': False, 
                'error': f'Cannot cancel order in {order.status} status'
            }
        
        # State transition
        order.status = 'cancelled'
        order.cancellation_reason = reason
        
        saved = self.repo.save(order)
        
        self.event_bus.publish(OrderCancelledEvent(
            order_id=order_id,
            reason=reason
        ))
        
        return {'success': True, 'order': saved.to_dict()}
    
    def get_customer_orders(self, customer_id: str, 
                           include_items: bool = False) -> List[Dict]:
        """
        Use Case: Query orders with optional data projection.
        """
        orders = self.repo.list({'customer_id': customer_id})
        
        # Projection: return only requested fields
        return [
            {
                'id': o.id,
                'status': o.status,
                'total': o.total,
                'item_count': len(o.items) if include_items else None,
                'items': o.items if include_items else None
            }
            for o in orders
        ]


# ─────────────────────────────────────────────────────────
# VIEW LAYER (Presentation Logic)
# ─────────────────────────────────────────────────────────

class BaseAPIView(View):
    """
    Base View: Common functionality for all API views.
    
    Handles: serialization, error formatting, authentication checks.
    """
    
    def __init__(self):
        self.service = None  # Set in subclasses
    
    def serialize_success(self, data: Dict, status: int = 200) -> JsonResponse:
        return JsonResponse({
            'success': True,
            'data': data
        }, status=status)
    
    def serialize_error(self, message: str, code: str = None, 
                       status: int = 400) -> JsonResponse:
        return JsonResponse({
            'success': False,
            'error': {
                'message': message,
                'code': code or 'BAD_REQUEST'
            }
        }, status=status)
    
    def parse_json_body(self, request) -> Dict:
        """Safely parse JSON request body"""
        try:
            return json.loads(request.body)
        except json.JSONDecodeError:
            return {}
    
    def get_pagination_params(self, request) -> Dict:
        """Extract and validate pagination parameters"""
        try:
            page = int(request.GET.get('page', 1))
            per_page = min(int(request.GET.get('per_page', 20)), 100)
            return {'page': page, 'per_page': per_page}
        except ValueError:
            return {'page': 1, 'per_page': 20}


class OrderView(BaseAPIView):
    """
    Concrete View: HTTP interface for order operations.
    
    Thin layer: delegates all logic to Service layer.
    """
    
    def __init__(self):
        super().__init__()
        self.service = OrderService()
    
    def post(self, request):
        """Create new order"""
        data = self.parse_json_body(request)
        
        # Input validation (presentation layer)
        if 'customer_id' not in data:
            return self.serialize_error('customer_id required', 'MISSING_FIELD')
        if 'items' not in data or not data['items']:
            return self.serialize_error('items required', 'MISSING_FIELD')
        
        # Delegate to service
        result = self.service.create_order(
            customer_id=data['customer_id'],
            items=data['items']
        )
        
        if result['success']:
            return self.serialize_success(result['order'], status=201)
        else:
            return self.serialize_error(
                result.get('errors', ['Unknown error'])[0],
                'VALIDATION_ERROR'
            )
    
    def get(self, request, order_id=None):
        """Get single order or list"""
        if order_id:
            # Single order
            order = self.service.repo.get(order_id)
            if not order:
                return self.serialize_error('Order not found', 'NOT_FOUND', 404)
            return self.serialize_success(order.to_dict())
        else:
            # List with filtering
            customer_id = request.GET.get('customer_id')
            if not customer_id:
                return self.serialize_error('customer_id filter required')
            
            include_items = request.GET.get('include') == 'items'
            orders = self.service.get_customer_orders(
                customer_id, 
                include_items=include_items
            )
            
            return self.serialize_success({
                'orders': orders,
                'count': len(orders)
            })


class OrderCancelView(BaseAPIView):
    """Specialized view for cancellation"""
    
    def __init__(self):
        super().__init__()
        self.service = OrderService()
    
    def post(self, request, order_id):
        data = self.parse_json_body(request)
        
        result = self.service.cancel_order(
            order_id=order_id,
            reason=data.get('reason', 'Customer request')
        )
        
        if result['success']:
            return self.serialize_success(result['order'])
        else:
            status = 404 if 'not found' in result['error'] else 400
            return self.serialize_error(result['error'], status=status)


# ─────────────────────────────────────────────────────────
# TEMPLATE LAYER (Response Formatting)
# ─────────────────────────────────────────────────────────

class ResponseFormatter(ABC):
    """Strategy for formatting API responses"""
    
    @abstractmethod
    def format(self, data: Dict, metadata: Dict = None) -> Dict: pass


class StandardJSONFormatter(ResponseFormatter):
    """Default REST API formatting"""
    
    def format(self, data: Dict, metadata: Dict = None) -> Dict:
        return {
            'data': data,
            'meta': metadata or {},
            'jsonapi': {'version': '1.0'}
        }


class HALJSONFormatter(ResponseFormatter):
    """Hypertext Application Language format"""
    
    def format(self, data: Dict, metadata: Dict = None) -> Dict:
        result = {'_embedded': data}
        
        if metadata and 'links' in metadata:
            result['_links'] = metadata['links']
        
        return result


class CSVFormatter(ResponseFormatter):
    """CSV download formatting"""
    
    def format(self, data: Dict, metadata: Dict = None) -> HttpResponse:
        import csv
        from io import StringIO
        
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys() if data else [])
        writer.writeheader()
        writer.writerows(data)
        
        response = HttpResponse(output.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="export.csv"'
        return response


class ContentNegotiationView(BaseAPIView):
    """
    View with content negotiation via Template pattern.
    
    Same data, different formats based on Accept header.
    """
    
    def __init__(self):
        self.formatters = {
            'application/json': StandardJSONFormatter(),
            'application/hal+json': HALJSONFormatter(),
            'text/csv': CSVFormatter(),
        }
        self.default_formatter = StandardJSONFormatter()
    
    def render(self, request, data: Dict, metadata: Dict = None):
        accept = request.META.get('HTTP_ACCEPT', 'application/json')
        
        # Find best match
        formatter = self.default_formatter
        for mime_type, fmt in self.formatters.items():
            if mime_type in accept:
                formatter = fmt
                break
        
        formatted = formatter.format(data, metadata)
        
        if isinstance(formatted, HttpResponse):
            return formatted
        return JsonResponse(formatted)


# ─────────────────────────────────────────────────────────
# URL ROUTING (Django URLs)
# ─────────────────────────────────────────────────────────

"""
# urls.py
from django.urls import path

urlpatterns = [
    path('orders/', OrderView.as_view(), name='order-list'),
    path('orders/<str:order_id>/', OrderView.as_view(), name='order-detail'),
    path('orders/<str:order_id>/cancel/', OrderCancelView.as_view(), name='order-cancel'),
]
"""


# Usage
if __name__ == "__main__":
    print("MVT ARCHITECTURE DEMONSTRATION")
    print("=" * 60)
    
    # Direct service usage (no HTTP)
    service = OrderService()
    
    # Create order
    result = service.create_order(
        customer_id="CUST-001",
        items=[
            {'sku': 'LAPTOP', 'price': 999.99, 'quantity': 1},
            {'sku': 'MOUSE', 'price': 29.99, 'quantity': 2}
        ]
    )
    
    if result['success']:
        order = result['order']
        print(f"Created order: {order['id']}")
        print(f"Total: ${order['total']}")
        
        # Cancel
        cancel_result = service.cancel_order(order['id'], "Changed my mind")
        print(f"Cancelled: {cancel_result['success']}")
```

---

## 17. CQRS (Command Query Responsibility Segregation)
**Intent:** Separate read and write operations for scalability and optimization.

### Implementation: Dual Model Architecture

```python
# cqrs/cqrs_system.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type
from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto
import json


# ─────────────────────────────────────────────────────────
# COMMAND SIDE (Write Model)
# ─────────────────────────────────────────────────────────

class Command(ABC):
    """Base class for all commands"""
    
    def __init__(self):
        self.id = f"CMD-{uuid.uuid4().hex[:8]}"
        self.timestamp = datetime.now()
    
    @abstractmethod
    def execute(self) -> Dict: pass


class CreateProductCommand(Command):
    """Command: Create new product"""
    
    def __init__(self, sku: str, name: str, price: float, 
                 stock: int, repository: 'ProductWriteRepository'):
        super().__init__()
        self.sku = sku
        self.name = name
        self.price = price
        self.stock = stock
        self.repo = repository
    
    def execute(self) -> Dict:
        # Validation
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        
        # Create aggregate
        product = ProductAggregate(
            sku=self.sku,
            name=self.name,
            price=self.price,
            stock=self.stock
        )
        
        # Persist
        self.repo.save(product)
        
        # Publish event for read model sync
        event = ProductCreatedEvent(
            sku=self.sku,
            name=self.name,
            price=self.price,
            stock=self.stock
        )
        EventPublisher.publish(event)
        
        return {
            'command_id': self.id,
            'product_sku': self.sku,
            'status': 'created'
        }


class UpdateStockCommand(Command):
    """Command: Adjust inventory"""
    
    def __init__(self, sku: str, delta: int, reason: str,
                 repository: 'ProductWriteRepository'):
        super().__init__()
        self.sku = sku
        self.delta = delta
        self.reason = reason
        self.repo = repository
    
    def execute(self) -> Dict:
        # Load aggregate
        product = self.repo.get(self.sku)
        if not product:
            raise ValueError(f"Product {self.sku} not found")
        
        # Business logic
        new_stock = product.stock + self.delta
        if new_stock < 0:
            raise ValueError("Insufficient stock")
        
        # Update
        product.stock = new_stock
        product.version += 1  # Optimistic locking
        
        self.repo.save(product)
        
        # Publish event
        EventPublisher.publish(StockUpdatedEvent(
            sku=self.sku,
            old_stock=product.stock - self.delta,
            new_stock=new_stock,
            reason=self.reason
        ))
        
        return {
            'command_id': self.id,
            'sku': self.sku,
            'new_stock': new_stock
        }


# Write Model Aggregate
class ProductAggregate:
    """Domain aggregate for write operations"""
    
    def __init__(self, sku: str, name: str, price: float, stock: int):
        self.sku = sku
        self.name = name
        self.price = price
        self.stock = stock
        self.version = 0
        self.created_at = datetime.now()
        self.updated_at = datetime.now()


# Write Repository
class ProductWriteRepository:
    """Optimized for transactional consistency"""
    
    def __init__(self, db_session):
        self.session = db_session
    
    def get(self, sku: str) -> Optional[ProductAggregate]:
        # Load from write-optimized table
        row = self.session.execute(
            "SELECT * FROM products_write WHERE sku = %s",
            (sku,)
        ).fetchone()
        
        if not row:
            return None
        
        product = ProductAggregate(
            sku=row['sku'],
            name=row['name'],
            price=row['price'],
            stock=row['stock']
        )
        product.version = row['version']
        return product
    
    def save(self, product: ProductAggregate) -> None:
        # Upsert with optimistic locking
        result = self.session.execute("""
            INSERT INTO products_write (sku, name, price, stock, version, updated_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            ON CONFLICT (sku) DO UPDATE SET
                name = EXCLUDED.name,
                price = EXCLUDED.price,
                stock = EXCLUDED.stock,
                version = products_write.version + 1,
                updated_at = NOW()
            WHERE products_write.version = %s
            RETURNING version
        """, (product.sku, product.name, product.price, 
              product.stock, product.version, product.version))
        
        if not result.fetchone():
            raise ConcurrentModificationError(
                f"Product {product.sku} was modified by another process"
            )


# ─────────────────────────────────────────────────────────
# QUERY SIDE (Read Model)
# ─────────────────────────────────────────────────────────

class Query(ABC):
    """Base class for all queries"""
    
    @abstractmethod
    def execute(self) -> Any: pass


class ProductSearchQuery(Query):
    """Query: Search products (complex read)"""
    
    def __init__(self, filters: Dict, sorter: 'ProductSorter',
                 read_repository: 'ProductReadRepository'):
        self.filters = filters
        self.sorter = sorter
        self.repo = read_repository
    
    def execute(self) -> List[Dict]:
        # Read from denormalized, query-optimized view
        products = self.repo.search(self.filters)
        
        # Apply sorting strategy
        sorted_products = self.sorter.sort(products)
        
        # Return DTO (Data Transfer Object)
        return [
            {
                'sku': p['sku'],
                'name': p['name'],
                'price': p['price'],
                'display_price': f"${p['price']:.2f}",
                'stock_status': self._calculate_status(p['stock']),
                'category_path': p.get('category_path'),  # Denormalized
                'review_count': p.get('review_count', 0),  # Pre-computed
                'average_rating': p.get('avg_rating', 0),  # Pre-computed
            }
            for p in sorted_products
        ]
    
    def _calculate_status(self, stock: int) -> str:
        if stock == 0:
            return 'out_of_stock'
        if stock < 10:
            return 'low_stock'
        return 'in_stock'


class ProductDetailQuery(Query):
    """Query: Single product with full details"""
    
    def __init__(self, sku: str, read_repository: 'ProductReadRepository'):
        self.sku = sku
        self.repo = read_repository
    
    def execute(self) -> Optional[Dict]:
        # Read from materialized view with all joins pre-computed
        product = self.repo.get_detail(self.sku)
        
        if not product:
            return None
        
        return {
            'sku': product['sku'],
            'name': product['name'],
            'description': product['description'],
            'price': product['price'],
            'stock': product['stock'],
            'images': product.get('images', []),  # JSON array
            'specifications': product.get('specs', {}),  # JSON object
            'related_products': product.get('related', []),  # Pre-computed
            'breadcrumbs': self._build_breadcrumbs(product['category_path']),
            'reviews': {
                'count': product['review_count'],
                'average': product['avg_rating'],
                'distribution': product['rating_distribution']  # Pre-aggregated
            }
        }
    
    def _build_breadcrumbs(self, category_path: str) -> List[Dict]:
        """Build navigation from denormalized path"""
        parts = category_path.split(' > ')
        return [
            {'name': part, 'url': f"/category/{part.lower()}"}
            for part in parts
        ]


# Read Repository - Optimized for queries
class ProductReadRepository:
    """Denormalized, read-optimized data access"""
    
    def __init__(self, db_session, cache_client=None):
        self.session = db_session
        self.cache = cache_client
    
    def search(self, filters: Dict) -> List[Dict]:
        # Build dynamic query for read-optimized table
        conditions = []
        params = []
        
        if 'category' in filters:
            conditions.append("category_slug = %s")
            params.append(filters['category'])
        
        if 'min_price' in filters:
            conditions.append("price >= %s")
            params.append(filters['min_price'])
        
        if 'max_price' in filters:
            conditions.append("price <= %s")
            params.append(filters['max_price'])
        
        if 'in_stock' in filters and filters['in_stock']:
            conditions.append("stock > 0")
        
        where_clause = " AND ".join(conditions) if conditions else "TRUE"
        
        # Use read replica
        sql = f"""
            SELECT sku, name, price, stock, category_path, 
                   review_count, avg_rating
            FROM products_read
            WHERE {where_clause}
            LIMIT %s OFFSET %s
        """
        params.extend([filters.get('limit', 20), filters.get('offset', 0)])
        
        result = self.session.execute(sql, params)
        return [dict(row) for row in result]
    
    def get_detail(self, sku: str) -> Optional[Dict]:
        cache_key = f"product:detail:{sku}"
        
        # Try cache
        if self.cache:
            cached = self.cache.get(cache_key)
            if cached:
                return json.loads(cached)
        
        # Read from materialized view
        result = self.session.execute("""
            SELECT * FROM product_details_mv
            WHERE sku = %s
        """, (sku,)).fetchone()
        
        if not result:
            return None
        
        data = dict(result)
        
        # Cache for 5 minutes
        if self.cache:
            self.cache.setex(cache_key, 300, json.dumps(data))
        
        return data


# Sorting strategies for query side
class ProductSorter(ABC):
    @abstractmethod
    def sort(self, products: List[Dict]) -> List[Dict]: pass

class PriceAscendingSorter(ProductSorter):
    def sort(self, products: List[Dict]) -> List[Dict]:
        return sorted(products, key=lambda p: p['price'])

class PopularitySorter(ProductSorter):
    def sort(self, products: List[Dict]) -> List[Dict]:
        return sorted(products, 
                     key=lambda p: (p.get('review_count', 0), p.get('avg_rating', 0)),
                     reverse=True)


# ─────────────────────────────────────────────────────────
# EVENT HANDLER: Sync Write to Read Model
# ─────────────────────────────────────────────────────────

class ProductEventHandler:
    """
    Event handler: Updates read model when write model changes.
    
    Maintains eventual consistency between models.
    """
    
    def __init__(self, read_db, cache):
        self.read_db = read_db
        self.cache = cache
    
    def handle_product_created(self, event: ProductCreatedEvent):
        """Denormalize and insert into read model"""
        # Insert into products_read
        self.read_db.execute("""
            INSERT INTO products_read 
            (sku, name, price, stock, category_slug, category_path, 
             review_count, avg_rating, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, 0, 0, NOW())
        """, (event.sku, event.name, event.price, event.stock,
              'uncategorized', 'All Products > Uncategorized'))
        
        # Invalidate any relevant caches
        self.cache.delete("products:search:*")
    
    def handle_stock_updated(self, event: StockUpdatedEvent):
        """Update stock in read model"""
        self.read_db.execute("""
            UPDATE products_read 
            SET stock = %s, updated_at = NOW()
            WHERE sku = %s
        """, (event.new_stock, event.sku))
        
        # Invalidate specific product cache
        self.cache.delete(f"product:detail:{event.sku}")
        
        # If stock went from 0 to >0, update search availability
        if event.old_stock == 0 and event.new_stock > 0:
            self.cache.delete("products:search:in_stock")


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Separate Databases
# ─────────────────────────────────────────────────────────

from django.db import connections


class DjangoCQRSConfig:
    """Django database routing for CQRS"""
    
    def db_for_read(self, model, **hints):
        """Route read queries to read replica"""
        if model._meta.app_label == 'products':
            return 'read_replica'
        return 'default'
    
    def db_for_write(self, model, **hints):
        """Route writes to primary"""
        if model._meta.app_label == 'products':
            return 'default'
        return 'default'


# Django settings
"""
DATABASES = {
    'default': {  # Write database (primary)
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': 'primary.db.internal',
        ...
    },
    'read_replica': {  # Read database (replica)
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': 'replica.db.internal',
        ...
    }
}

DATABASE_ROUTERS = ['myapp.cqrs.DjangoCQRSConfig']
"""


# Usage
if __name__ == "__main__":
    print("CQRS PATTERN DEMONSTRATION")
    print("=" * 60)
    
    # Command side
    write_repo = ProductWriteRepository(None)  # Mock session
    
    create_cmd = CreateProductCommand(
        sku="LAPTOP-001",
        name="Pro Laptop",
        price=1299.99,
        stock=50,
        repository=write_repo
    )
    
    try:
        result = create_cmd.execute()
        print(f"Command result: {result}")
    except Exception as e:
        print(f"Command failed: {e}")
    
    # Query side (different model, optimized for reads)
    read_repo = ProductReadRepository(None, None)
    
    search = ProductSearchQuery(
        filters={'category': 'laptops', 'in_stock': True},
        sorter=PopularitySorter(),
        read_repository=read_repo
    )
    
    # Results are denormalized, no joins needed
    print(f"\nSearch query ready (would return DTOs)")
```

---

## 18. Event Sourcing
**Intent:** Store state changes as events; reconstruct state by replaying.

### Implementation: Event Store with Snapshots

```python
# event_sourcing/event_store.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum, auto
import json
import hashlib
from copy import deepcopy


# ─────────────────────────────────────────────────────────
# DOMAIN EVENTS
# ─────────────────────────────────────────────────────────

@dataclass(frozen=True)
class DomainEvent:
    """
    Immutable domain event.
    
    frozen=True makes it hashable and truly immutable.
    """
    aggregate_id: str
    event_type: str
    version: int  # Aggregate version
    timestamp: datetime
    payload: Dict[str, Any]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict:
        return {
            'aggregate_id': self.aggregate_id,
            'event_type': self.event_type,
            'version': self.version,
            'timestamp': self.timestamp.isoformat(),
            'payload': self.payload,
            'metadata': self.metadata
        }
    
    def with_version(self, version: int) -> 'DomainEvent':
        """Create copy with different version"""
        return DomainEvent(
            aggregate_id=self.aggregate_id,
            event_type=self.event_type,
            version=version,
            timestamp=self.timestamp,
            payload=deepcopy(self.payload),
            metadata=deepcopy(self.metadata)
        )


# Concrete events
class BankAccountOpened(DomainEvent):
    @staticmethod
    def create(account_id: str, owner_name: str, 
               initial_deposit: float = 0) -> DomainEvent:
        return DomainEvent(
            aggregate_id=account_id,
            event_type='account_opened',
            version=1,
            timestamp=datetime.now(),
            payload={
                'owner_name': owner_name,
                'initial_deposit': initial_deposit,
                'currency': 'USD'
            },
            metadata={'source': 'online_banking'}
        )


class MoneyDeposited(DomainEvent):
    @staticmethod
    def create(account_id: str, amount: float, 
               description: str, version: int) -> DomainEvent:
        return DomainEvent(
            aggregate_id=account_id,
            event_type='money_deposited',
            version=version,
            timestamp=datetime.now(),
            payload={
                'amount': amount,
                'description': description
            },
            metadata={}
        )


class MoneyWithdrawn(DomainEvent):
    @staticmethod
    def create(account_id: str, amount: float, 
               atm_location: str, version: int) -> DomainEvent:
        return DomainEvent(
            aggregate_id=account_id,
            event_type='money_withdrawn',
            version=version,
            timestamp=datetime.now(),
            payload={
                'amount': amount,
                'atm_location': atm_location
            },
            metadata={}
        )


class AccountFrozen(DomainEvent):
    @staticmethod
    def create(account_id: str, reason: str, 
               by_user: str, version: int) -> DomainEvent:
        return DomainEvent(
            aggregate_id=account_id,
            event_type='account_frozen',
            version=version,
            timestamp=datetime.now(),
            payload={
                'reason': reason,
                'frozen_by': by_user
            },
            metadata={}
        )


# ─────────────────────────────────────────────────────────
# AGGREGATE ROOT
# ─────────────────────────────────────────────────────────

class BankAccount:
    """
    Aggregate root: Reconstructs state from events.
    
    No direct state modification - only via applying events.
    """
    
    def __init__(self, account_id: str):
        self._id = account_id
        self._balance = 0.0
        self._owner_name = ""
        self._is_frozen = False
        self._version = 0  # Event count
        self._uncommitted_events: List[DomainEvent] = []
        self._transaction_history: List[Dict] = []
    
    # Factory method: Reconstruct from event stream
    @classmethod
    def from_events(cls, account_id: str, 
                    events: List[DomainEvent]) -> 'BankAccount':
        account = cls(account_id)
        for event in events:
            account._apply(event)
        return account
    
    def _apply(self, event: DomainEvent) -> None:
        """
        State mutation ONLY happens here.
        
        No business logic - just state updates.
        """
        if event.event_type == 'account_opened':
            self._owner_name = event.payload['owner_name']
            self._balance = event.payload['initial_deposit']
        
        elif event.event_type == 'money_deposited':
            self._balance += event.payload['amount']
            self._transaction_history.append({
                'type': 'deposit',
                'amount': event.payload['amount'],
                'description': event.payload['description'],
                'date': event.timestamp
            })
        
        elif event.event_type == 'money_withdrawn':
            self._balance -= event.payload['amount']
            self._transaction_history.append({
                'type': 'withdrawal',
                'amount': event.payload['amount'],
                'location': event.payload['atm_location'],
                'date': event.timestamp
            })
        
        elif event.event_type == 'account_frozen':
            self._is_frozen = True
        
        self._version = event.version
    
    # Business methods: Create events, don't modify state directly
    def deposit(self, amount: float, description: str) -> DomainEvent:
        if self._is_frozen:
            raise AccountFrozenError("Cannot deposit to frozen account")
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        event = MoneyDeposited.create(
            self._id, amount, description, self._version + 1
        )
        self._apply(event)  # Optimistic apply
        self._uncommitted_events.append(event)
        return event
    
    def withdraw(self, amount: float, atm_location: str) -> DomainEvent:
        if self._is_frozen:
            raise AccountFrozenError("Cannot withdraw from frozen account")
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self._balance:
            raise InsufficientFunds(f"Balance {self._balance} < {amount}")
        
        event = MoneyWithdrawn.create(
            self._id, amount, atm_location, self._version + 1
        )
        self._apply(event)
        self._uncommitted_events.append(event)
        return event
    
    def freeze(self, reason: str, by_user: str) -> DomainEvent:
        if self._is_frozen:
            raise ValueError("Account already frozen")
        
        event = AccountFrozen.create(
            self._id, reason, by_user, self._version + 1
        )
        self._apply(event)
        self._uncommitted_events.append(event)
        return event
    
    def get_uncommitted_events(self) -> List[DomainEvent]:
        """Events to be persisted"""
        return self._uncommitted_events.copy()
    
    def mark_committed(self) -> None:
        """Clear uncommitted events after successful persistence"""
        self._uncommitted_events.clear()
    
    # Read-only properties
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def balance(self) -> float:
        return self._balance
    
    @property
    def is_frozen(self) -> bool:
        return self._is_frozen
    
    @property
    def version(self) -> int:
        return self._version
    
    def to_snapshot(self) -> Dict:
        """Create snapshot for performance"""
        return {
            'aggregate_id': self._id,
            'version': self._version,
            'balance': self._balance,
            'owner_name': self._owner_name,
            'is_frozen': self._is_frozen,
            'transaction_count': len(self._transaction_history)
        }


# ─────────────────────────────────────────────────────────
# EVENT STORE
# ─────────────────────────────────────────────────────────

class EventStore:
    """
    Append-only store for domain events.
    
    Supports: event appending, stream reading, snapshots
    """
    
    def __init__(self, db_connection, snapshot_store=None):
        self.db = db_connection
        self.snapshots = snapshot_store
        self._subscribers: List[Callable] = []
    
    def append(self, aggregate_id: str, events: List[DomainEvent], 
               expected_version: int = None) -> bool:
        """
        Append events with optimistic concurrency control.
        """
        with self.db.transaction() as txn:
            # Check current version
            current = self._get_current_version(txn, aggregate_id)
            
            if expected_version is not None and current != expected_version:
                raise ConcurrencyException(
                    f"Expected version {expected_version}, found {current}"
                )
            
            # Append events
            for event in events:
                if event.version != current + 1:
                    raise ValueError(
                        f"Event version {event.version} out of sequence"
                    )
                
                txn.execute("""
                    INSERT INTO events (
                        aggregate_id, event_type, version, 
                        payload, metadata, occurred_at
                    ) VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    event.aggregate_id,
                    event.event_type,
                    event.version,
                    json.dumps(event.payload),
                    json.dumps(event.metadata),
                    event.timestamp
                ))
                
                current += 1
            
            # Notify subscribers
            for event in events:
                self._notify_subscribers(event)
            
            return True
    
    def get_events(self, aggregate_id: str, 
                   from_version: int = 1) -> List[DomainEvent]:
        """Read event stream for an aggregate"""
        rows = self.db.execute("""
            SELECT * FROM events 
            WHERE aggregate_id = %s AND version >= %s
            ORDER BY version ASC
        """, (aggregate_id, from_version))
        
        return [self._row_to_event(row) for row in rows]
    
    def get_all_events(self, after_position: int = None, 
                       event_types: List[str] = None) -> List[DomainEvent]:
        """Read all events (for projections, replay)"""
        sql = "SELECT * FROM events WHERE 1=1"
        params = []
        
        if after_position:
            sql += " AND id > %s"
            params.append(after_position)
        
        if event_types:
            placeholders = ', '.join(['%s'] * len(event_types))
            sql += f" AND event_type IN ({placeholders})"
            params.extend(event_types)
        
        sql += " ORDER BY id ASC"
        
        rows = self.db.execute(sql, params)
        return [self._row_to_event(row) for row in rows]
    
    def save_snapshot(self, aggregate_id: str, snapshot: Dict) -> None:
        """Save aggregate snapshot for fast reconstruction"""
        self.db.execute("""
            INSERT INTO snapshots (aggregate_id, version, data, created_at)
            VALUES (%s, %s, %s, NOW())
            ON CONFLICT (aggregate_id) DO UPDATE SET
                version = EXCLUDED.version,
                data = EXCLUDED.data,
                created_at = NOW()
        """, (aggregate_id, snapshot['version'], json.dumps(snapshot)))
    
    def get_snapshot(self, aggregate_id: str) -> Optional[Dict]:
        """Retrieve latest snapshot"""
        row = self.db.execute("""
            SELECT data FROM snapshots 
            WHERE aggregate_id = %s 
            ORDER BY version DESC LIMIT 1
        """, (aggregate_id,)).fetchone()
        
        return json.loads(row['data']) if row else None
    
    def subscribe(self, handler: Callable[[DomainEvent], None]) -> None:
        """Subscribe to all new events"""
        self._subscribers.append(handler)
    
    def _notify_subscribers(self, event: DomainEvent) -> None:
        for handler in self._subscribers:
            try:
                handler(event)
            except Exception as e:
                print(f"Subscriber error: {e}")
    
    def _get_current_version(self, txn, aggregate_id: str) -> int:
        row = txn.execute("""
            SELECT MAX(version) as v FROM events 
            WHERE aggregate_id = %s
        """, (aggregate_id,)).fetchone()
        return row['v'] or 0
    
    def _row_to_event(self, row) -> DomainEvent:
        return DomainEvent(
            aggregate_id=row['aggregate_id'],
            event_type=row['event_type'],
            version=row['version'],
            timestamp=row['occurred_at'],
            payload=json.loads(row['payload']),
            metadata=json.loads(row['metadata'])
        )


# ─────────────────────────────────────────────────────────
# REPOSITORY: Event Sourced Aggregate Access
# ─────────────────────────────────────────────────────────

class EventSourcedRepository:
    """
    Repository for event-sourced aggregates.
    
    Handles: snapshot optimization, full reconstruction
    """
    
    def __init__(self, event_store: EventStore):
        self.store = event_store
    
    def get_by_id(self, aggregate_id: str) -> Optional[BankAccount]:
        # Try snapshot first
        snapshot = self.store.get_snapshot(aggregate_id)
        
        if snapshot:
            # Reconstruct from snapshot + recent events
            account = BankAccount(aggregate_id)
            account._balance = snapshot['balance']
            account._owner_name = snapshot['owner_name']
            account._is_frozen = snapshot['is_frozen']
            account._version = snapshot['version']
            
            # Get events after snapshot
            events = self.store.get_events(
                aggregate_id, 
                from_version=snapshot['version'] + 1
            )
        else:
            # Full reconstruction from all events
            events = self.store.get_events(aggregate_id)
            if not events:
                return None
            
            account = BankAccount.from_events(aggregate_id, events)
        
        # Apply recent events
        for event in events:
            account._apply(event)
        
        return account
    
    def save(self, aggregate: BankAccount) -> None:
        """Persist uncommitted events"""
        events = aggregate.get_uncommitted_events()
        if not events:
            return
        
        # Optimistic concurrency check
        expected_version = aggregate.version - len(events)
        
        self.store.append(
            aggregate.id,
            events,
            expected_version=expected_version
        )
        
        aggregate.mark_committed()
        
        # Create snapshot every 10 events
        if aggregate.version % 10 == 0:
            self.store.save_snapshot(aggregate.id, aggregate.to_snapshot())


# ─────────────────────────────────────────────────────────
# PROJECTIONS: Read Model Builders
# ─────────────────────────────────────────────────────────

class AccountBalanceProjection:
    """
    Projection: Maintains current balances for queries.
    
    Listens to events, updates read-optimized view.
    """
    
    def __init__(self, read_db):
        self.db = read_db
    
    def handle(self, event: DomainEvent) -> None:
        handlers = {
            'account_opened': self._on_opened,
            'money_deposited': self._on_deposited,
            'money_withdrawn': self._on_withdrawn,
        }
        
        handler = handlers.get(event.event_type)
        if handler:
            handler(event)
    
    def _on_opened(self, event: DomainEvent):
        self.db.execute("""
            INSERT INTO account_balances_read 
            (account_id, owner_name, balance, status, opened_at)
            VALUES (%s, %s, %s, 'active', NOW())
        """, (
            event.aggregate_id,
            event.payload['owner_name'],
            event.payload['initial_deposit']
        ))
    
    def _on_deposited(self, event: DomainEvent):
        self.db.execute("""
            UPDATE account_balances_read 
            SET balance = balance + %s, last_transaction_at = NOW()
            WHERE account_id = %s
        """, (event.payload['amount'], event.aggregate_id))
    
    def _on_withdrawn(self, event: DomainEvent):
        self.db.execute("""
            UPDATE account_balances_read 
            SET balance = balance - %s, last_transaction_at = NOW()
            WHERE account_id = %s
        """, (event.payload['amount'], event.aggregate_id))


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Event Store Models
# ─────────────────────────────────────────────────────────

from django.db import models


class StoredEvent(models.Model):
    """Django model for event store"""
    id = models.BigAutoField(primary_key=True)  # Global ordering
    aggregate_id = models.CharField(max_length=100, db_index=True)
    event_type = models.CharField(max_length=50, db_index=True)
    version = models.IntegerField()
    payload = models.JSONField()
    metadata = models.JSONField(default=dict)
    occurred_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        unique_together = [('aggregate_id', 'version')]
        indexes = [
            models.Index(fields=['event_type', 'occurred_at']),
            models.Index(fields=['id']),  # For catch-up subscriptions
        ]
        ordering = ['id']


class Snapshot(models.Model):
    aggregate_id = models.CharField(max_length=100, primary_key=True)
    version = models.IntegerField()
    data = models.JSONField()
    created_at = models.DateTimeField(auto_now=True)


# Usage
if __name__ == "__main__":
    print("EVENT SOURCING DEMONSTRATION")
    print("=" * 60)
    
    # Open account
    account = BankAccount("ACC-12345")
    
    # Simulate applying opening event
    open_event = BankAccountOpened.create(
        "ACC-12345", "Alice Smith", 100.0
    )
    account._apply(open_event)
    account._uncommitted_events.append(open_event)
    
    print(f"Opened: {account._owner_name}, Balance: ${account.balance}")
    
    # Deposit
    account.deposit(50.0, "Paycheck")
    print(f"After deposit: ${account.balance}")
    
    # Withdraw
    account.withdraw(30.0, "ATM-Downtown")
    print(f"After withdrawal: ${account.balance}")
    
    # Uncommitted events
    print(f"\nUncommitted events: {len(account.get_uncommitted_events())}")
    for evt in account.get_uncommitted_events():
        print(f"  v{evt.version}: {evt.event_type}")
    
    # Snapshot
    print(f"\nSnapshot: {account.to_snapshot()}")
```

---

## 19. Hexagonal Architecture (Ports & Adapters)
**Intent:** Isolate domain logic from external concerns via ports and adapters.

### Implementation: Clean Architecture Implementation

```python
# hexagonal/ports_and_adapters.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type, Callable
from dataclasses import dataclass
from datetime import datetime
import json


# ─────────────────────────────────────────────────────────
# DOMAIN (Inner Hexagon) - No external dependencies
# ─────────────────────────────────────────────────────────

@dataclass
class Order:
    """Domain entity: Pure business logic"""
    id: str
    customer_email: str
    items: List[Dict]
    total: float
    status: str = "pending"
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        self._validate()
    
    def _validate(self):
        if not self.customer_email or '@' not in self.customer_email:
            raise ValueError("Invalid email")
        if not self.items:
            raise ValueError("Order must have items")
        if self.total < 0:
            raise ValueError("Total cannot be negative")
    
    def can_cancel(self) -> bool:
        return self.status in ["pending", "paid"]
    
    def cancel(self) -> None:
        if not self.can_cancel():
            raise DomainException(f"Cannot cancel order in {self.status} status")
        self.status = "cancelled"


class DomainException(Exception):
    pass


# ─────────────────────────────────────────────────────────
# PORTS (Interfaces domain expects from outside)
# ─────────────────────────────────────────────────────────

class ForInventory(ABC):
    """
    Outbound Port: Domain needs inventory operations.
    
    Implemented by adapters (database, API, mock).
    """
    
    @abstractmethod
    def reserve_items(self, items: List[Dict]) -> str:
        """Reserve inventory, return reservation ID"""
        pass
    
    @abstractmethod
    def release_reservation(self, reservation_id: str) -> None:
        pass


class ForPayment(ABC):
    """Outbound Port: Domain needs payment processing"""
    
    @abstractmethod
    def charge(self, amount: float, currency: str, 
               card_token: str) -> Dict:
        """Process payment, return transaction details"""
        pass
    
    @abstractmethod
    def refund(self, transaction_id: str) -> None:
        pass


class ForNotification(ABC):
    """Outbound Port: Domain needs to send notifications"""
    
    @abstractmethod
    def send_order_confirmation(self, email: str, order_details: Dict) -> None:
        pass


class ForOrderRepository(ABC):
    """Outbound Port: Domain needs persistence"""
    
    @abstractmethod
    def save(self, order: Order) -> None:
        pass
    
    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        pass


# ─────────────────────────────────────────────────────────
# DRIVEN ADAPTERS (Implement outbound ports)
# ─────────────────────────────────────────────────────────

class DatabaseOrderRepository(ForOrderRepository):
    """Adapter: PostgreSQL implementation of repository port"""
    
    def __init__(self, db_connection):
        self.db = db_connection
    
    def save(self, order: Order) -> None:
        self.db.execute("""
            INSERT INTO orders (id, customer_email, items, total, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO UPDATE SET
                status = EXCLUDED.status,
                items = EXCLUDED.items
        """, (
            order.id, order.customer_email, json.dumps(order.items),
            order.total, order.status, order.created_at
        ))
    
    def get_by_id(self, order_id: str) -> Optional[Order]:
        row = self.db.execute(
            "SELECT * FROM orders WHERE id = %s", (order_id,)
        ).fetchone()
        
        if not row:
            return None
        
        return Order(
            id=row['id'],
            customer_email=row['customer_email'],
            items=json.loads(row['items']),
            total=row['total'],
            status=row['status'],
            created_at=row['created_at']
        )


class StripePaymentAdapter(ForPayment):
    """Adapter: Stripe implementation of payment port"""
    
    def __init__(self, api_key: str, http_client=None):
        self.api_key = api_key
        self.http = http_client or requests
    
    def charge(self, amount: float, currency: str, card_token: str) -> Dict:
        # Call Stripe API
        response = self.http.post(
            "https://api.stripe.com/v1/charges",
            auth=(self.api_key, ''),
            data={
                'amount': int(amount * 100),
                'currency': currency.lower(),
                'source': card_token
            }
        )
        result = response.json()
        
        return {
            'success': result['status'] == 'succeeded',
            'transaction_id': result['id'],
            'amount': result['amount'] / 100,
            'masked_card': result['payment_method_details']['card']['last4']
        }
    
    def refund(self, transaction_id: str) -> None:
        self.http.post(
            "https://api.stripe.com/v1/refunds",
            auth=(self.api_key, ''),
            data={'charge': transaction_id}
        )


class MockPaymentAdapter(ForPayment):
    """Adapter: Test double for payment port"""
    
    def __init__(self):
        self.charges = []
        self.should_fail = False
    
    def charge(self, amount: float, currency: str, card_token: str) -> Dict:
        if self.should_fail:
            raise Exception("Payment declined")
        
        txn_id = f"mock_{datetime.now().timestamp()}"
        self.charges.append({
            'id': txn_id,
            'amount': amount,
            'card': card_token
        })
        
        return {
            'success': True,
            'transaction_id': txn_id,
            'amount': amount,
            'masked_card': '4242'
        }
    
    def refund(self, transaction_id: str) -> None:
        pass


class SMTPEmailAdapter(ForNotification):
    """Adapter: SMTP email implementation"""
    
    def __init__(self, smtp_host: str, from_address: str):
        self.smtp_host = smtp_host
        self.from_address = from_address
    
    def send_order_confirmation(self, email: str, order_details: Dict) -> None:
        import smtplib
        from email.mime.text import MIMEText
        
        msg = MIMEText(f"Order {order_details['id']} confirmed!")
        msg['Subject'] = 'Order Confirmation'
        msg['From'] = self.from_address
        msg['To'] = email
        
        with smtplib.SMTP(self.smtp_host) as server:
            server.send_message(msg)


class ConsoleNotificationAdapter(ForNotification):
    """Adapter: Print to console (for development)"""
    
    def send_order_confirmation(self, email: str, order_details: Dict) -> None:
        print(f"[EMAIL] To: {email}")
        print(f"        Order {order_details['id']} confirmed")
        print(f"        Total: ${order_details['total']}")


# ─────────────────────────────────────────────────────────
# DRIVING ADAPTERS (Trigger domain logic)
# ─────────────────────────────────────────────────────────

class ForManagingOrders(ABC):
    """Inbound Port: What the application offers"""
    
    @abstractmethod
    def create_order(self, email: str, items: List[Dict]) -> Dict:
        pass
    
    @abstractmethod
    def get_order(self, order_id: str) -> Optional[Dict]:
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> Dict:
        pass


class OrderService(ForManagingOrders):
    """
    Application Service: Implements inbound port.
    
    Orchestrates domain logic and outbound adapters.
    """
    
    def __init__(self,
                 repository: ForOrderRepository,
                 inventory: ForInventory,
                 payment: ForPayment,
                 notification: ForNotification):
        self.repo = repository
        self.inventory = inventory
        self.payment = payment
        self.notification = notification
    
    def create_order(self, email: str, items: List[Dict]) -> Dict:
        # Calculate total
        total = sum(item['price'] * item['quantity'] for item in items)
        
        # Create domain object
        order = Order(
            id=f"ORD-{datetime.now().timestamp()}",
            customer_email=email,
            items=items,
            total=total
        )
        
        # Reserve inventory
        reservation_id = self.inventory.reserve_items(items)
        
        try:
            # Persist order
            self.repo.save(order)
            
            # Send notification
            self.notification.send_order_confirmation(
                email,
                {'id': order.id, 'total': order.total, 'items': len(items)}
            )
            
            return {
                'success': True,
                'order_id': order.id,
                'total': order.total
            }
            
        except Exception as e:
            # Compensate inventory reservation
            self.inventory.release_reservation(reservation_id)
            raise
    
    def get_order(self, order_id: str) -> Optional[Dict]:
        order = self.repo.get_by_id(order_id)
        if not order:
            return None
        
        return {
            'id': order.id,
            'email': order.customer_email,
            'total': order.total,
            'status': order.status,
            'items': order.items
        }
    
    def cancel_order(self, order_id: str) -> Dict:
        order = self.repo.get_by_id(order_id)
        if not order:
            return {'success': False, 'error': 'Order not found'}
        
        try:
            order.cancel()
            self.repo.save(order)
            
            # Refund if paid
            if order.status == "paid":
                # Would need to store transaction_id
                pass
            
            return {'success': True, 'order_id': order.id, 'status': order.status}
            
        except DomainException as e:
            return {'success': False, 'error': str(e)}


# ─────────────────────────────────────────────────────────
# INFRASTRUCTURE: Wiring everything together
# ─────────────────────────────────────────────────────────

class ApplicationConfig:
    """Dependency injection configuration"""
    
    @staticmethod
    def production() -> ForManagingOrders:
        db = create_postgres_connection()
        return OrderService(
            repository=DatabaseOrderRepository(db),
            inventory=InventoryAPIAdapter("http://inventory.internal"),
            payment=StripePaymentAdapter("sk_live_xxx"),
            notification=SMTPEmailAdapter("smtp.company.com", "orders@company.com")
        )
    
    @staticmethod
    def testing() -> ForManagingOrders:
        return OrderService(
            repository=InMemoryOrderRepository(),
            inventory=MockInventoryAdapter(),
            payment=MockPaymentAdapter(),
            notification=ConsoleNotificationAdapter()
        )


# ─────────────────────────────────────────────────────────
# DJANGO ADAPTER: HTTP Interface
# ─────────────────────────────────────────────────────────

from django.http import JsonResponse
from django.views import View


class DjangoOrderController(View):
    """
    Driving Adapter: HTTP interface.
    
    Adapts Django HTTP to application inbound port.
    """
    
    def __init__(self):
        self.app = ApplicationConfig.production()
    
    def post(self, request):
        """Create order"""
        data = json.loads(request.body)
        
        result = self.app.create_order(
            email=data['email'],
            items=data['items']
        )
        
        status = 201 if result['success'] else 400
        return JsonResponse(result, status=status)
    
    def get(self, request, order_id):
        """Get order"""
        order = self.app.get_order(order_id)
        
        if not order:
            return JsonResponse({'error': 'Not found'}, status=404)
        
        return JsonResponse(order)


class DjangoOrderCancelController(View):
    """Separate controller for specific action"""
    
    def __init__(self):
        self.app = ApplicationConfig.production()
    
    def post(self, request, order_id):
        result = self.app.cancel_order(order_id)
        status = 200 if result['success'] else 400
        return JsonResponse(result, status=status)


# ─────────────────────────────────────────────────────────
# CLI ADAPTER: Command line interface
# ─────────────────────────────────────────────────────────

import argparse


class CLIAdapter:
    """Driving Adapter: Command line"""
    
    def __init__(self, app: ForManagingOrders):
        self.app = app
    
    def run(self, args=None):
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()
        
        # Create command
        create_parser = subparsers.add_parser('create')
        create_parser.add_argument('--email', required=True)
        create_parser.add_argument('--items', required=True, help='JSON array')
        create_parser.set_defaults(func=self._create)
        
        # Get command
        get_parser = subparsers.add_parser('get')
        get_parser.add_argument('order_id')
        get_parser.set_defaults(func=self._get)
        
        args = parser.parse_args(args)
        if hasattr(args, 'func'):
            args.func(args)
    
    def _create(self, args):
        items = json.loads(args.items)
        result = self.app.create_order(args.email, items)
        print(json.dumps(result, indent=2))
    
    def _get(self, args):
        order = self.app.get_order(args.order_id)
        print(json.dumps(order, indent=2, default=str))


# Usage
if __name__ == "__main__":
    print("HEXAGONAL ARCHITECTURE DEMONSTRATION")
    print("=" * 60)
    
    # Test configuration (no external dependencies)
    app = ApplicationConfig.testing()
    
    # Create order
    result = app.create_order(
        "customer@example.com",
        [
            {'sku': 'BOOK-001', 'price': 29.99, 'quantity': 2},
            {'sku': 'MUG-001', 'price': 15.00, 'quantity': 1}
        ]
    )
    print(f"Created: {result}")
    
    # Get order
    order_id = result['order_id']
    order = app.get_order(order_id)
    print(f"Retrieved: {order}")
    
    # Cancel
    cancel_result = app.cancel_order(order_id)
    print(f"Cancelled: {cancel_result}")
    
    # Try cancel again (should fail)
    second_cancel = app.cancel_order(order_id)
    print(f"Second cancel: {second_cancel}")
```

---

## 20. Microservices Patterns
**Patterns for distributed systems**

### Implementation: Service Mesh Components

```python
# microservices/service_patterns.py
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import hashlib
import hmac
import requests
from functools import wraps
import time
import random


# ─────────────────────────────────────────────────────────
# API GATEWAY PATTERN
# ─────────────────────────────────────────────────────────

class ServiceRegistry:
    """Dynamic service discovery"""
    
    def __init__(self):
        self._services: Dict[str, List[Dict]] = {}
        self._health_checks: Dict[str, Callable] = {}
    
    def register(self, service_name: str, instance: Dict) -> None:
        """Register service instance"""
        if service_name not in self._services:
            self._services[service_name] = []
        
        instance['registered_at'] = datetime.now()
        instance['last_heartbeat'] = datetime.now()
        self._services[service_name].append(instance)
    
    def deregister(self, service_name: str, instance_id: str) -> None:
        """Remove instance"""
        if service_name in self._services:
            self._services[service_name] = [
                i for i in self._services[service_name]
                if i.get('id') != instance_id
            ]
    
    def get_healthy_instances(self, service_name: str) -> List[Dict]:
        """Return only healthy instances"""
        instances = self._services.get(service_name, [])
        healthy = []
        
        for instance in instances:
            check = self._health_checks.get(service_name)
            if check is None or check(instance):
                # Check heartbeat
                last_beat = instance.get('last_heartbeat')
                if last_beat and datetime.now() - last_beat < timedelta(minutes=5):
                    healthy.append(instance)
        
        return healthy
    
    def get_instance(self, service_name: str, strategy: str = 'round_robin') -> Optional[Dict]:
        """Get instance using load balancing strategy"""
        healthy = self.get_healthy_instances(service_name)
        if not healthy:
            return None
        
        if strategy == 'round_robin':
            # Simple round-robin (would track index in production)
            return healthy[0]
        elif strategy == 'random':
            return random.choice(healthy)
        elif strategy == 'least_connections':
            return min(healthy, key=lambda x: x.get('active_connections', 0))
        
        return healthy[0]


class APIGateway:
    """
    API Gateway: Single entry point for all clients.
    
    Handles: routing, auth, rate limiting, request aggregation
    """
    
    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        self._routes: Dict[str, Dict] = {}
        self._middleware: List[Callable] = []
        self._rate_limiter = TokenBucketRateLimiter()
    
    def add_route(self, path: str, service: str, 
                  path_rewrite: str = None,
                  auth_required: bool = True,
                  rate_limit: int = 100) -> None:
        """Configure routing rule"""
        self._routes[path] = {
            'service': service,
            'path_rewrite': path_rewrite,
            'auth_required': auth_required,
            'rate_limit': rate_limit
        }
    
    def add_middleware(self, middleware: Callable) -> None:
        self._middleware.append(middleware)
    
    def handle_request(self, request: Dict) -> Dict:
        """Process incoming request"""
        path = request['path']
        
        # Find matching route
        route = self._match_route(path)
        if not route:
            return {'status': 404, 'error': 'Not found'}
        
        # Execute middleware chain
        context = {'request': request, 'route': route}
        for mw in self._middleware:
            result = mw(context)
            if result:  # Short-circuit if middleware returns response
                return result
        
        # Rate limiting
        client_id = request.get('headers', {}).get('X-Client-ID', 'anonymous')
        if not self._rate_limiter.allow_request(client_id, route['rate_limit']):
            return {'status': 429, 'error': 'Rate limit exceeded'}
        
        # Authentication
        if route['auth_required']:
            auth_result = self._authenticate(request)
            if not auth_result['valid']:
                return {'status': 401, 'error': 'Unauthorized'}
            context['user'] = auth_result['user']
        
        # Route to service
        target_path = route['path_rewrite'] or path
        return self._proxy_request(route['service'], target_path, request, context)
    
    def _match_route(self, path: str) -> Optional[Dict]:
        """Find best matching route"""
        # Simple prefix matching (would use regex in production)
        for route_path, config in self._routes.items():
            if path.startswith(route_path):
                return config
        return None
    
    def _authenticate(self, request: Dict) -> Dict:
        """JWT validation"""
        token = request.get('headers', {}).get('Authorization', '').replace('Bearer ', '')
        # Validate JWT...
        return {'valid': True, 'user': {'id': 'user_123'}}
    
    def _proxy_request(self, service: str, path: str, 
                       request: Dict, context: Dict) -> Dict:
        """Forward to backend service"""
        instance = self.registry.get_instance(service)
        if not instance:
            return {'status': 503, 'error': 'Service unavailable'}
        
        url = f"http://{instance['host']}:{instance['port']}{path}"
        
        try:
            response = requests.request(
                method=request['method'],
                url=url,
                headers={k: v for k, v in request.get('headers', {}).items() 
                        if k.lower() not in ['host', 'content-length']},
                json=request.get('body'),
                timeout=30
            )
            
            return {
                'status': response.status_code,
                'headers': dict(response.headers),
                'body': response.json() if response.content else None
            }
        except requests.Timeout:
            return {'status': 504, 'error': 'Gateway timeout'}
        except Exception as e:
            return {'status': 502, 'error': str(e)}


# ─────────────────────────────────────────────────────────
# CIRCUIT BREAKER PATTERN
# ─────────────────────────────────────────────────────────

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, reject fast
    HALF_OPEN = "half_open"  # Testing recovery


class CircuitBreaker:
    """
    Circuit Breaker: Fail fast when service is unhealthy.
    
    Prevents cascade failures in distributed systems.
    """
    
    def __init__(self, 
                 failure_threshold: int = 5,
                 recovery_timeout: float = 30.0,
                 half_open_max_calls: int = 3):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[float] = None
        self._lock = threading.Lock()
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        with self._lock:
            if self.state == CircuitState.OPEN:
                if time.time() - self.last_failure_time > self.recovery_timeout:
                    self.state = CircuitState.HALF_OPEN
                    self.success_count = 0
                    print("[CircuitBreaker] Entering HALF_OPEN state")
                else:
                    raise CircuitBreakerOpen("Service unavailable (circuit open)")
            
            if self.state == CircuitState.HALF_OPEN and self.success_count >= self.half_open_max_calls:
                raise CircuitBreakerOpen("Testing in progress")
        
        # Execute
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _on_success(self):
        with self._lock:
            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.half_open_max_calls:
                    print("[CircuitBreaker] CLOSED (recovered)")
                    self.state = CircuitState.CLOSED
                    self.failure_count = 0
            else:
                self.failure_count = max(0, self.failure_count - 1)
    
    def _on_failure(self):
        with self._lock:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.state == CircuitState.HALF_OPEN:
                print("[CircuitBreaker] OPEN (recovery failed)")
                self.state = CircuitState.OPEN
            elif self.failure_count >= self.failure_threshold:
                print("[CircuitBreaker] OPEN (threshold reached)")
                self.state = CircuitState.OPEN


class CircuitBreakerOpen(Exception):
    pass


# Decorator for easy application
def circuit_breaker(cb: CircuitBreaker):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            return cb.call(func, *args, **kwargs)
        return wrapper
    return decorator


# ─────────────────────────────────────────────────────────
# SAGA PATTERN (Distributed Transactions)
# ─────────────────────────────────────────────────────────

class SagaStep(ABC):
    """Single step in saga with compensation"""
    
    def __init__(self, name: str):
        self.name = name
        self.result: Any = None
        self.error: Optional[str] = None
    
    @abstractmethod
    def execute(self, context: Dict) -> bool:
        """Execute step, return success/failure"""
        pass
    
    @abstractmethod
    def compensate(self, context: Dict) -> bool:
        """Undo this step if saga fails later"""
        pass


class SagaOrchestrator:
    """
    Saga: Manage long-running transaction across services.
    
    Coordinates multiple steps with compensation on failure.
    """
    
    def __init__(self, name: str):
        self.name = name
        self.steps: List[SagaStep] = []
        self.completed_steps: List[SagaStep] = []
        self.context: Dict = {}
        self.status = "pending"
    
    def add_step(self, step: SagaStep) -> 'SagaOrchestrator':
        self.steps.append(step)
        return self
    
    def execute(self, initial_context: Dict) -> Dict:
        """Execute saga with compensation on failure"""
        self.context = initial_context
        self.status = "running"
        
        try:
            for step in self.steps:
                print(f"[Saga] Executing step: {step.name}")
                
                success = step.execute(self.context)
                
                if success:
                    self.completed_steps.append(step)
                    self.context[f"{step.name}_result"] = step.result
                else:
                    # Failure - compensate completed steps
                    print(f"[Saga] Step {step.name} failed: {step.error}")
                    self._compensate()
                    self.status = "failed"
                    return {
                        'success': False,
                        'failed_step': step.name,
                        'error': step.error,
                        'compensated_steps': len(self.completed_steps)
                    }
            
            self.status = "completed"
            return {
                'success': True,
                'context': self.context,
                'steps_completed': len(self.steps)
            }
            
        except Exception as e:
            print(f"[Saga] Exception: {e}")
            self._compensate()
            self.status = "failed"
            raise
    
    def _compensate(self):
        """Undo completed steps in reverse order"""
        print(f"[Saga] Compensating {len(self.completed_steps)} steps...")
        
        for step in reversed(self.completed_steps):
            try:
                print(f"[Saga] Compensating: {step.name}")
                step.compensate(self.context)
            except Exception as e:
                print(f"[Saga] Compensation failed for {step.name}: {e}")
                # Log for manual intervention


# Concrete saga steps for order processing
class ReserveInventoryStep(SagaStep):
    def __init__(self, inventory_service_url: str):
        super().__init__("reserve_inventory")
        self.url = inventory_service_url
        self.reservation_id: Optional[str] = None
    
    def execute(self, context: Dict) -> bool:
        items = context.get('items', [])
        
        try:
            response = requests.post(
                f"{self.url}/reserve",
                json={'items': items},
                timeout=10
            )
            
            if response.status_code == 200:
                self.reservation_id = response.json()['reservation_id']
                self.result = self.reservation_id
                return True
            else:
                self.error = response.text
                return False
        except Exception as e:
            self.error = str(e)
            return False
    
    def compensate(self, context: Dict) -> bool:
        if self.reservation_id:
            requests.post(
                f"{self.url}/release",
                json={'reservation_id': self.reservation_id}
            )
        return True


class ProcessPaymentStep(SagaStep):
    def __init__(self, payment_service_url: str):
        super().__init__("process_payment")
        self.url = payment_service_url
        self.transaction_id: Optional[str] = None
    
    def execute(self, context: Dict) -> bool:
        try:
            response = requests.post(
                f"{self.url}/charge",
                json={
                    'amount': context.get('total'),
                    'card_token': context.get('payment_token')
                },
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                self.transaction_id = result['transaction_id']
                self.result = result
                return True
            else:
                self.error = "Payment declined"
                return False
        except Exception as e:
            self.error = str(e)
            return False
    
    def compensate(self, context: Dict) -> bool:
        if self.transaction_id:
            requests.post(
                f"{self.url}/refund",
                json={'transaction_id': self.transaction_id}
            )
        return True


class CreateShipmentStep(SagaStep):
    def __init__(self, shipping_service_url: str):
        super().__init__("create_shipment")
        self.url = shipping_service_url
        self.shipment_id: Optional[str] = None
    
    def execute(self, context: Dict) -> bool:
        # Only execute if payment succeeded
        if 'process_payment_result' not in context:
            self.error = "Payment not completed"
            return False
        
        try:
            response = requests.post(
                f"{self.url}/shipments",
                json={
                    'order_id': context.get('order_id'),
                    'address': context.get('shipping_address')
                },
                timeout=10
            )
            
            if response.status_code == 201:
                result = response.json()
                self.shipment_id = result['shipment_id']
                self.result = result
                return True
            else:
                self.error = response.text
                return False
        except Exception as e:
            self.error = str(e)
            return False
    
    def compensate(self, context: Dict) -> bool:
        if self.shipment_id:
            requests.delete(f"{self.url}/shipments/{self.shipment_id}")
        return True


# ─────────────────────────────────────────────────────────
# DJANGO INTEGRATION: Service Configuration
# ─────────────────────────────────────────────────────────

from django.conf import settings


class DjangoServiceConfig:
    """Django-specific service configuration"""
    
    @staticmethod
    def get_service_client(service_name: str):
        """Factory for service clients with circuit breaker"""
        config = settings.MICROSERVICES.get(service_name, {})
        
        # Create client with circuit breaker
        cb = CircuitBreaker(
            failure_threshold=config.get('cb_threshold', 5),
            recovery_timeout=config.get('cb_timeout', 30)
        )
        
        return ServiceClient(
            base_url=config['url'],
            circuit_breaker=cb,
            timeout=config.get('timeout', 10),
            retries=config.get('retries', 3)
        )


class ServiceClient:
    """HTTP client for inter-service communication"""
    
    def __init__(self, base_url: str, circuit_breaker: CircuitBreaker,
                 timeout: int = 10, retries: int = 3):
        self.base_url = base_url
        self.cb = circuit_breaker
        self.timeout = timeout
        self.retries = retries
    
    def get(self, path: str, **kwargs):
        return self._request('GET', path, **kwargs)
    
    def post(self, path: str, **kwargs):
        return self._request('POST', path, **kwargs)
    
    def _request(self, method: str, path: str, **kwargs):
        """Execute with circuit breaker and retry"""
        url = f"{self.base_url}{path}"
        
        @circuit_breaker(self.cb)
        def do_request():
            for attempt in range(self.retries):
                try:
                    response = requests.request(
                        method, url,
                        timeout=self.timeout,
                        headers={'X-Request-ID': generate_request_id()},
                        **kwargs
                    )
                    return response
                except requests.Timeout:
                    if attempt == self.retries - 1:
                        raise
                    time.sleep(2 ** attempt)  # Exponential backoff
        
        return do_request()


# Django middleware for distributed tracing
class TracingMiddleware:
    """Add correlation IDs for request tracing across services"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Extract or generate correlation ID
        correlation_id = request.META.get('HTTP_X_CORRELATION_ID') or str(uuid.uuid4())
        request.correlation_id = correlation_id
        
        # Add to response
        response = self.get_response(request)
        response['X-Correlation-ID'] = correlation_id
        
        return response


# ─────────────────────────────────────────────────────────
# BFF (BACKEND FOR FRONTEND) PATTERN
# ─────────────────────────────────────────────────────────

class BFFService:
    """
    Backend for Frontend: Specialized API per client type.
    
    Mobile, Web, and Admin each get optimized endpoints.
    """
    
    def __init__(self, client_type: str, service_registry: ServiceRegistry):
        self.client_type = client_type
        self.registry = service_registry
        self._optimizers = {
            'mobile': MobileOptimizer(),
            'web': WebOptimizer(),
            'admin': AdminOptimizer()
        }
    
    def get_product_detail(self, product_id: str) -> Dict:
        """Aggregate data from multiple services for specific client"""
        
        # Fetch from multiple services in parallel
        with ThreadPoolExecutor(max_workers=3) as executor:
            product_future = executor.submit(
                self._call_service, 'product-service', f'/products/{product_id}'
            )
            inventory_future = executor.submit(
                self._call_service, 'inventory-service', f'/stock/{product_id}'
            )
            reviews_future = executor.submit(
                self._call_service, 'review-service', f'/reviews/{product_id}'
            )
            
            product = product_future.result()
            inventory = inventory_future.result()
            reviews = reviews_future.result()
        
        # Aggregate and optimize for client type
        raw_data = {
            'product': product,
            'stock': inventory,
            'reviews': reviews
        }
        
        optimizer = self._optimizers.get(self.client_type)
        return optimizer.optimize(raw_data)
    
    def _call_service(self, service: str, path: str) -> Dict:
        instance = self.registry.get_instance(service)
        url = f"http://{instance['host']}:{instance['port']}{path}"
        response = requests.get(url, timeout=5)
        return response.json()


class MobileOptimizer:
    """Optimize responses for mobile constraints"""
    
    def optimize(self, data: Dict) -> Dict:
        return {
            'id': data['product']['id'],
            'name': data['product']['name'],
            'price': data['product']['price'],
            'in_stock': data['stock']['quantity'] > 0,
            'rating': data['reviews']['average'],
            # Omit: detailed specs, full review text, related products
            'image_url': self._select_mobile_image(data['product']['images'])
        }
    
    def _select_mobile_image(self, images: List[Dict]) -> str:
        # Return smallest suitable image
        mobile_images = [i for i in images if i['size'] == 'mobile']
        return mobile_images[0]['url'] if mobile_images else images[0]['url']


class WebOptimizer:
    """Full data for web clients"""
    
    def optimize(self, data: Dict) -> Dict:
        return {
            **data['product'],
            'inventory': data['stock'],
            'reviews': {
                'summary': {
                    'average': data['reviews']['average'],
                    'count': data['reviews']['count']
                },
                'recent': data['reviews']['items'][:5]
            },
            'related_products': data['product'].get('related', [])
        }


class AdminOptimizer:
    """Complete data with operational fields"""
    
    def optimize(self, data: Dict) -> Dict:
        return {
            **data,  # Everything
            'cost_price': data['product'].get('cost_price'),  # Internal only
            'supplier_info': data['product'].get('supplier'),
            'inventory_history': data['stock'].get('history', [])
        }


# ─────────────────────────────────────────────────────────
# SIDECAR PATTERN
# ─────────────────────────────────────────────────────────

class SidecarProcess:
    """
    Sidecar: Co-located auxiliary process.
    
    Handles: logging, monitoring, configuration, proxying
    """
    
    def __init__(self, main_process_port: int):
        self.main_port = main_process_port
        self.metrics = MetricsCollector()
        self.config_watcher = ConfigWatcher()
    
    def run(self):
        """Start sidecar services"""
        # Health check proxy
        start_http_server(port=self.main_port + 1000)  # Sidecar port
        
        # Log aggregation
        self._start_log_shipper()
        
        # Metrics collection
        self._start_metrics_exporter()
        
        # Configuration hot-reload
        self._start_config_watcher()


class DjangoSidecarMiddleware:
    """Django middleware implementing sidecar concerns"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.metrics = {}
        self.config_cache = {}
    
    def __call__(self, request):
        start_time = time.time()
        
        # Pre-request: check feature flags
        feature_flags = self._get_feature_flags()
        request.features = feature_flags
        
        # Execute main request
        response = self.get_response(request)
        
        # Post-request: collect metrics
        duration = time.time() - start_time
        self._record_metrics(request, response, duration)
        
        # Add observability headers
        response['X-Response-Time'] = f"{duration:.3f}s"
        response['X-Cache-Status'] = self._get_cache_status()
        
        return response
    
    def _get_feature_flags(self) -> Dict:
        """Fetch from configuration sidecar"""
        # In production: call localhost:9901/config
        return {'new_checkout_flow': True, 'beta_feature': False}
    
    def _record_metrics(self, request, response, duration: float):
        """Send to metrics sidecar"""
        metric = {
            'path': request.path,
            'method': request.method,
            'status': response.status_code,
            'duration': duration,
            'timestamp': datetime.now().isoformat()
        }
        # Send to sidecar on localhost:9901/metrics
        requests.post('http://localhost:9901/metrics', json=metric)


# Usage
if __name__ == "__main__":
    print("MICROSERVICES PATTERNS DEMONSTRATION")
    print("=" * 60)
    
    # Service registry
    registry = ServiceRegistry()
    registry.register('payment-service', {
        'id': 'payment-1',
        'host': 'payment.internal',
        'port': 8080,
        'active_connections': 5
    })
    
    # API Gateway
    gateway = APIGateway(registry)
    gateway.add_route('/api/orders', 'order-service', auth_required=True)
    gateway.add_route('/api/products', 'product-service', auth_required=False)
    
    # Test request
    test_request = {
        'path': '/api/orders',
        'method': 'POST',
        'headers': {'Authorization': 'Bearer token123', 'X-Client-ID': 'mobile-app'},
        'body': {'items': [{'sku': 'ABC', 'qty': 2}]}
    }
    
    # Circuit breaker
    cb = CircuitBreaker(failure_threshold=3, recovery_timeout=10)
    
    @circuit_breaker(cb)
    def call_payment_service():
        # Simulate flaky service
        if random.random() < 0.7:
            raise Exception("Payment service timeout")
        return {'status': 'success'}
    
    print("\n--- Circuit Breaker Test ---")
    for i in range(10):
        try:
            result = call_payment_service()
            print(f"Call {i+1}: Success")
        except CircuitBreakerOpen:
            print(f"Call {i+1}: Circuit OPEN (fast fail)")
        except Exception as e:
            print(f"Call {i+1}: Error - {e}")
        time.sleep(1)
    
    # Saga
    print("\n--- Saga Pattern ---")
    saga = SagaOrchestrator("place_order")
    saga.add_step(ReserveInventoryStep("http://inventory:8080"))
    saga.add_step(ProcessPaymentStep("http://payment:8080"))
    saga.add_step(CreateShipmentStep("http://shipping:8080"))
    
    result = saga.execute({
        'order_id': 'ORD-123',
        'items': [{'sku': 'LAPTOP', 'qty': 1}],
        'total': 999.99,
        'payment_token': 'tok_visa',
        'shipping_address': {'city': 'NYC'}
    })
    print(f"Saga result: {result}")
```

---

# PART VI: DECISION FRAMEWORKS & BEST PRACTICES

## 21. Pattern Selection Decision Trees

### Creational Patterns Decision Tree

```
Need to create objects?
│
├─► Exactly one instance required?
│   ├─► Global access needed? ──► SINGLETON
│   │   └─► Testability concerns? ──► Use DI container instead
│   │
│   └─► Single state shared? ──► BORG (Monostate)
│
├─► Object creation is complex (many steps/optional params)?
│   ├─► Different representations needed? ──► BUILDER
│   └─► Construction algorithm varies? ──► BUILDER + Director
│
├─► Family of related objects?
│   ├─► Runtime selection of family? ──► ABSTRACT FACTORY
│   └─► Compile-time selection? ──► Factory module + imports
│
├─► Subclass decides which object to create?
│   └─► FACTORY METHOD
│
└─► Copy existing object as template?
    └─► PROTOTYPE (or Python's copy.deepcopy)
```

### Structural Patterns Decision Tree

```
Need to organize classes/objects?
│
├─► Incompatible interfaces to connect?
│   ├─► One-way adaptation? ──► ADAPTER (object)
│   ├─► Two-way adaptation? ──► ADAPTER (two-way)
│   └─► Multiple adaptations? ──► ADAPTER + Facade
│
├─► Complex subsystem to simplify?
│   └─► FACADE
│
├─► Add responsibilities dynamically?
│   ├─► Single object, multiple wrappers? ──► DECORATOR
│   └─► Different interface needed? ──► PROXY
│
├─► Tree structure (part-whole hierarchy)?
│   └─► COMPOSITE
│
├─► Abstraction and implementation vary independently?
│   └─► BRIDGE
│
└─► Many similar objects, memory constrained?
    └─► FLYWEIGHT (or interning/cache)
```

### Behavioral Patterns Decision Tree

```
Need to manage algorithms or communication?
│
├─► Algorithm family, interchangeable?
│   ├─► Client chooses algorithm? ──► STRATEGY
│   └─► Algorithm skeleton fixed, steps vary? ──► TEMPLATE METHOD
│
├─► Object behavior changes with state?
│   └─► STATE (or State Machine library)
│
├─► One-to-many notification?
│   ├─► Push model? ──► OBSERVER
│   ├─► Pull model? ──► OBSERVER (lazy)
│   └─► Complex routing? ──► EVENT BUS / Mediator
│
├─► Request handling chain?
│   └─► CHAIN OF RESPONSIBILITY
│
├─► Request needs queue/log/undo?
│   └─► COMMAND
│
├─► Sequential access without exposing internals?
│   └─► ITERATOR (or Python generator)
│
├─► Simplified interface to complex system?
│   └─► FACADE (structural) or MEDIATOR (behavioral)
│
└─► Capture and restore object state?
    └─► MEMENTO (or serialization)
```

### Architectural Patterns Decision Tree

```
System architecture concerns?
│
├─► UI/Data separation?
│   ├─► Simple web app? ──► MVC/MVT (Django)
│   ├─► Complex UI with state? ──► MVVM
│   └─► API-only backend? ──► Service Layer + Repository
│
├─► Read/Write load patterns differ significantly?
│   └─► CQRS + Event Sourcing (if audit needed)
│
├─► Complex domain logic?
│   ├─► Ubiquitous language needed? ──► DDD (Bounded Contexts)
│   └─► Transaction boundaries complex? ──► DDD Aggregates
│
├─► External integration complexity?
│   └─► Ports & Adapters / HEXAGONAL
│
├─► Multiple independent deployable units?
│   ├─► Shared database acceptable? ──► Modular Monolith
│   └─► True independence needed? ──► MICROSERVICES
│       ├─► Service discovery? ──► Service Registry
│       ├─► Cross-service transactions? ──► SAGA
│       ├─► API aggregation? ──► API GATEWAY / BFF
│       └─► Resilience? ──► CIRCUIT BREAKER + Bulkhead
│
└─► High throughput, low latency?
    └─► EVENT-DRIVEN / Reactive
```

---

## 22. Django-Specific Implementation Guide

### Django Project Structure by Pattern

```
my_project/
├── apps/
│   ├── orders/                    # Bounded Context (DDD)
│   │   ├── domain/                # Domain layer
│   │   │   ├── models.py          # Aggregates, Entities
│   │   │   ├── value_objects.py   # Value objects
│   │   │   └── events.py          # Domain events
│   │   ├── application/           # Application layer
│   │   │   ├── services.py        # Use cases
│   │   │   └── commands.py        # Command handlers
│   │   ├── infrastructure/        # Infrastructure layer
│   │   │   ├── persistence/
│   │   │   │   ├── repositories.py  # Repository implementations
│   │   │   │   └── models.py        # Django ORM models
│   │   │   ├── messaging/
│   │   │   │   └── event_publisher.py
│   │   │   └── external/
│   │   │       └── payment_gateway.py
│   │   └── interfaces/            # Interface adapters
│   │       ├── http/
│   │       │   ├── views.py       # Django views
│   │       │   ├── serializers.py # DRF serializers
│   │       │   └── urls.py
│   │       └── cli/
│   │           └── commands.py    # Django management commands
│   │
│   └── products/                  # Another bounded context
│
├── shared/                        # Shared kernel
│   ├── domain/
│   │   └── base_classes.py        # Abstract Entity, ValueObject
│   ├── infrastructure/
│   │   ├── event_bus.py           # Shared event infrastructure
│   │   └── circuit_breaker.py
│   └── interfaces/
│       └── middleware.py          # Shared middleware
│
├── config/                        # Configuration
│   ├── settings/
│   │   ├── base.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py                    # Root URL conf
│   └── wsgi.py
│
└── requirements/
    ├── base.txt
    └── production.txt
```

### Django Settings by Environment

```python
# config/settings/base.py
import os

# Pattern: Abstract Factory for database selection
DATABASE_FACTORY = {
    'postgresql': 'shared.infrastructure.persistence.PostgresFactory',
    'mysql': 'shared.infrastructure.persistence.MySQLFactory',
}

# Pattern: Strategy for caching
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.getenv('REDIS_URL', 'redis://localhost:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    },
    'local': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# Pattern: Chain of Responsibility for middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'shared.interfaces.middleware.CorrelationIdMiddleware',      # Sidecar pattern
    'shared.interfaces.middleware.LoggingMiddleware',              # Decorator pattern
    'shared.interfaces.middleware.RateLimitMiddleware',            # Token bucket
    'shared.interfaces.middleware.CircuitBreakerMiddleware',       # Circuit breaker
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    # ...
]

# Pattern: Plugin architecture
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    # ...
    'apps.orders',
    'apps.products',
]

# Pattern: Feature flags (Strategy pattern)
FEATURE_FLAGS = {
    'new_checkout_flow': os.getenv('FEATURE_NEW_CHECKOUT', 'false').lower() == 'true',
    'beta_pricing_engine': os.getenv('FEATURE_BETA_PRICING', 'false').lower() == 'true',
}

# Pattern: Service registry for microservices
MICROSERVICES = {
    'payment': {
        'url': os.getenv('PAYMENT_SERVICE_URL', 'http://payment:8080'),
        'timeout': 10,
        'retries': 3,
        'cb_threshold': 5,
        'cb_timeout': 30,
    },
    'inventory': {
        'url': os.getenv('INVENTORY_SERVICE_URL', 'http://inventory:8080'),
        'timeout': 5,
        'retries': 2,
    },
}
```

---

## 23. Anti-Patterns and Warnings

### Common Python/Django Pattern Misuses

| Anti-Pattern | Problem | Solution |
|-------------|---------|----------|
| **God Object** | Single class knows/does everything | Split into cohesive classes, use Facade for coordination |
| **Anemic Domain Model** | Models are just data bags, logic in services | Move business logic to domain models |
| **Spaghetti Callbacks** | Nested async callbacks | Use async/await, structured concurrency |
| **Magic Strings/Numbers** | Hardcoded values scattered | Use enums, constants, configuration objects |
| **Premature Abstraction** | Complex patterns for simple problems | Start simple, refactor when patterns emerge |
| **Abstract Class Overuse** | Deep inheritance hierarchies | Favor composition, use Protocols for interfaces |
| **Singleton Overuse** | Everything is singleton | Use dependency injection, scoped lifetimes |
| **Microservices for Everything** | Distributed monolith | Start modular monolith, extract when boundaries clear |

### Django-Specific Warnings

```python
# ❌ ANTI-PATTERN: Fat models with everything
class Order(models.Model):
    # 50 fields...
    # Business logic mixed with ORM
    # Signal handlers defined inline
    # External API calls in save()
    pass

# ✅ PATTERN: Separated concerns
class Order(models.Model):  # ORM model - data only
    customer = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20)

class OrderDomain:  # Domain logic
    def can_cancel(self) -> bool:
        return self.status in ['pending', 'paid']
    
    def calculate_total(self, items: List[Item]) -> Decimal:
        return sum(item.price for item in items)

class OrderService:  # Application coordination
    def create_order(self, user, items):
        domain = OrderDomain()
        total = domain.calculate_total(items)
        # Persistence, events, etc.

# ❌ ANTI-PATTERN: Views with business logic
def checkout_view(request):
    # 200 lines of validation, calculation, payment, email...
    pass

# ✅ PATTERN: Thin views, thick services
def checkout_view(request):
    service = CheckoutService()
    result = service.process(request.user, request.data)
    return Response(result)

# ❌ ANTI-PATTERN: Direct ORM queries everywhere
def get_report():
    orders = Order.objects.filter(...).select_related(...).prefetch_related(...)
    # Complex aggregation inline
    return process(orders)

# ✅ PATTERN: Repository abstraction
class OrderRepository:
    def get_for_report(self, filters: ReportFilter) -> List[OrderDTO]:
        # Optimized query, caching, read replica
        pass

# ❌ ANTI-PATTERN: Circular imports via signals
# models.py imports signals.py which imports models.py

# ✅ PATTERN: Lazy import, app-ready signal
from django.apps import AppConfig

class OrdersConfig(AppConfig):
    def ready(self):
        from . import signals  # Import here to avoid circularity
```

---

## 24. Testing Patterns

```python
# testing/pattern_tests.py
import unittest
from unittest.mock import Mock, patch, MagicMock
from django.test import TestCase, override_settings


# Pattern: Test Double (Mock, Stub, Fake, Spy)

class TestOrderService(unittest.TestCase):
    """Unit test with mocked dependencies"""
    
    def setUp(self):
        # Arrange: Create test doubles
        self.repo = Mock(spec=OrderRepository)
        self.payment = Mock(spec=PaymentGateway)
        self.notifier = Mock(spec=NotificationService)
        
        self.service = OrderService(self.repo, self.payment, self.notifier)
    
    def test_create_order_success(self):
        # Arrange
        self.repo.save.return_value = Order(id='ORD-1', total=100.0)
        
        # Act
        result = self.service.create('customer@example.com', [])
        
        # Assert
        self.assertTrue(result['success'])
        self.repo.save.assert_called_once()
        self.notifier.send_confirmation.assert_called_once()
    
    def test_create_order_payment_failure_rolls_back(self):
        # Arrange: Payment fails
        self.payment.charge.side_effect = PaymentError("Declined")
        
        # Act/Assert
        with self.assertRaises(PaymentError):
            self.service.create('customer@example.com', [])
        
        # Verify compensation
        self.repo.save.assert_called_once()
        # Would verify rollback called...

# Pattern: Given-When-Then (BDD style)

class TestOrderStateMachine(unittest.TestCase):
    """State pattern testing"""
    
    def test_pending_to_paid_transition(self):
        # Given
        order = OrderAggregate()
        order.apply(AccountOpenedEvent())
        
        # When
        order.deposit(100.0)
        
        # Then
        self.assertEqual(order.balance, 100.0)
        self.assertEqual(order.state, PaidState)
        self.assertEqual(len(order.uncommitted_events), 2)

# Pattern: Contract Tests

class RepositoryContractTests:
    """Abstract tests for any repository implementation"""
    
    def test_save_and_retrieve(self):
        order = Order(id='test', total=50.0)
        self.repo.save(order)
        
        retrieved = self.repo.get_by_id('test')
        self.assertEqual(retrieved.total, 50.0)
    
    def test_list_with_filter(self):
        # ... test filtering

class TestInMemoryRepository(RepositoryContractTests, unittest.TestCase):
    """Concrete implementation test"""
    
    def setUp(self):
        self.repo = InMemoryOrderRepository()

class TestPostgresRepository(RepositoryContractTests, TestCase):
    """Integration test with real database"""
    
    databases = ['default', 'replica']
    
    def setUp(self):
        self.repo = PostgresOrderRepository(connections['default'])

# Pattern: Event Sourcing Test

class TestEventSourcing(unittest.TestCase):
    
    def test_aggregate_reconstruction(self):
        # Given: Historical events
        events = [
            AccountOpenedEvent(balance=100),
            MoneyDepositedEvent(amount=50),
            MoneyWithdrawnEvent(amount=30)
        ]
        
        # When: Reconstruct
        account = BankAccount.from_events('ACC-1', events)
        
        # Then: State correct
        self.assertEqual(account.balance, 120)
        
        # And: Can continue operating
        account.deposit(10)
        self.assertEqual(account.balance, 130)

# Pattern: Load Testing with Circuit Breaker

class TestCircuitBreaker(unittest.TestCase):
    
    def test_opens_after_failures(self):
        cb = CircuitBreaker(failure_threshold=3)
        failing_func = Mock(side_effect=Exception("Fail"))
        
        # Trigger failures
        for _ in range(3):
            try:
                cb.call(failing_func)
            except:
                pass
        
        # Circuit should be open
        with self.assertRaises(CircuitBreakerOpen):
            cb.call(Mock())  # Would succeed, but circuit open

# Django integration test with real HTTP
class TestAPIIntegration(TestCase):
    
    def test_order_workflow(self):
        # End-to-end test
        response = self.client.post('/api/orders/', {
            'customer_email': 'test@example.com',
            'items': [{'sku': 'TEST', 'price': 10.0, 'qty': 1}]
        })
        
        self.assertEqual(response.status_code, 201)
        order_id = response.json()['order_id']
        
        # Verify created
        response = self.client.get(f'/api/orders/{order_id}/')
        self.assertEqual(response.status_code, 200)
```

---

## 25. Complete Quick Reference

### Pattern-to-Python Mapping

| Pattern | Python Implementation | Django Integration |
|---------|----------------------|------------------|
| **Singleton** | `__new__`, `lru_cache`, module-level | Settings, Cache, DB connections |
| **Factory** | `__init_subclass__`, registry dict | Dynamic form/widget creation |
| **Builder** | `@dataclass`, method chaining | QuerySet, Form builders |
| **Adapter** | `__getattr__` delegation | ORM adapters, API clients |
| **Decorator** | `@wraps`, `__getattr__` | Middleware, view decorators |
| **Facade** | Module-level functions | Service layer, management commands |
| **Composite** | `__iter__`, `collections.abc` | MPTT, formsets, admin inlines |
| **Bridge** | Composition + protocols | Multi-database, multi-tenant |
| **Strategy** | `functools.singledispatch` | Authentication backends, storage |
| **Observer** | `django.dispatch.Signal` | Model signals, WebSocket consumers |
| **State** | State machine libraries | Workflow models, order states |
| **Command** | Celery tasks, management commands | Background jobs, migrations |
| **Template Method** | `abc.ABC` with `abstractmethod` | Generic views, model admins |
| **Iterator** | Generators, `__iter__` | QuerySets, pagination |
| **MVT/MVC** | Django's built-in structure | Views, Models, Templates |
| **CQRS** | Separate read/write models | Database routing, materialized views |
| **Event Sourcing** | `django-event-sourcing` library | Audit logs, activity streams |
| **Hexagonal** | Dependency injection | Services, repositories, adapters |
| **Microservices** | Django + DRF as service | Service clients, API gateway |

### When to Use What: Speed Guide

```
Need it fast and simple? → Start with Django CBVs, fat models
Growing complexity? → Extract service layer, repositories
Multiple frontends? → Add BFF, API serializers
High read load? → Add caching, read replicas
Audit requirements? → Event sourcing for critical data
Team scaling? → Bounded contexts, modular monolith
True independence needed? → Microservices with sagas
```

---

This completes the comprehensive resource covering all major design patterns and architectural approaches for Python and Django development. Each pattern includes production-ready code, Django integration, testing approaches, and decision frameworks for practical application.
