"""
Patterns Covered:
Singleton (Thread-safe)
Registry Pattern
Plugin Architecture
Dependency Injection Container
Code Lab: DI Container with Autowiring
"""
# di_container.py
from typing import TypeVar, Type, Dict, Any, Callable, get_type_hints
from functools import wraps
import inspect

T = TypeVar('T')

class Container:
    """Advanced Dependency Injection Container with autowiring"""
    
    def __init__(self):
        self._registrations: Dict[Type, Callable] = {}
        self._singletons: Dict[Type, Any] = {}
        self._scopes: Dict[str, Dict[Type, Any]] = {}
    
    def register(self, interface: Type, implementation: Type = None, 
                 factory: Callable = None, instance: Any = None,
                 scope: str = "transient"):
        """Register a service with the container"""
        if instance:
            self._singletons[interface] = instance
        elif factory:
            self._registrations[interface] = factory
        elif implementation:
            self._registrations[interface] = lambda: self._create_instance(implementation)
        else:
            self._registrations[interface] = lambda: self._create_instance(interface)
        
        if scope == "singleton" and interface not in self._singletons:
            self._singletons[interface] = None  # Mark for lazy initialization
    
    def _create_instance(self, cls: Type) -> Any:
        """Automatically resolve constructor dependencies"""
        if cls in self._singletons and self._singletons[cls] is not None:
            return self._singletons[cls]
        
        # Get constructor signature
        try:
            sig = inspect.signature(cls.__init__)
            params = list(sig.parameters.items())[1:]  # Skip 'self'
        except ValueError:
            params = []
        
        # Resolve dependencies
        dependencies = {}
        type_hints = get_type_hints(cls.__init__)
        
        for name, param in params:
            if param.default is not inspect.Parameter.empty:
                continue  # Skip optional params
            
            hint = type_hints.get(name)
            if hint:
                dependencies[name] = self.resolve(hint)
        
        instance = cls(**dependencies)
        
        if cls in self._singletons:
            self._singletons[cls] = instance
        
        return instance
    
    def resolve(self, interface: Type[T]) -> T:
        """Resolve a service from the container"""
        if interface in self._singletons and self._singletons[interface] is not None:
            return self._singletons[interface]
        
        if interface not in self._registrations:
            # Try to auto-register concrete class
            if inspect.isclass(interface):
                return self._create_instance(interface)
            raise KeyError(f"No registration for {interface}")
        
        return self._registrations[interface]()

    def inject(self, func: Callable) -> Callable:
        """Decorator for dependency injection"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            sig = inspect.signature(func)
            for name, param in sig.parameters.items():
                if name not in kwargs and param.annotation in self._registrations:
                    kwargs[name] = self.resolve(param.annotation)
            return func(*args, **kwargs)
        return wrapper

# Usage Example
from abc import ABC, abstractmethod

class DatabaseConnection(ABC):
    @abstractmethod
    def query(self, sql: str): pass

class PostgresConnection(DatabaseConnection):
    def query(self, sql: str):
        return f"PostgreSQL: {sql}"

class UserRepository:
    def __init__(self, db: DatabaseConnection):
        self.db = db
    
    def get_user(self, id: int):
        return self.db.query(f"SELECT * FROM users WHERE id={id}")

# Setup
container = Container()
container.register(DatabaseConnection, PostgresConnection, scope="singleton")
container.register(UserRepository)

# Usage
repo = container.resolve(UserRepository)
print(repo.get_user(1))  # PostgreSQL: SELECT * FROM users WHERE id=1