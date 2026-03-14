"""
System Design & Production Patterns
Week 12: Production-Ready Patterns
Topics:
Circuit Breaker pattern
Bulkhead pattern for resource isolation
Retry and timeout patterns
Health checks and graceful degradation
Code Lab: Resilience Patterns
"""
# resilience.py
import time
from enum import Enum
from typing import Callable, Any, Optional
from functools import wraps
import threading

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if recovered

class CircuitBreaker:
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
        with self._lock:
            if self.state == CircuitState.OPEN:
                if time.time() - self.last_failure_time > self.recovery_timeout:
                    self.state = CircuitState.HALF_OPEN
                    self.success_count = 0
                else:
                    raise CircuitBreakerOpen("Service unavailable")
            
            if self.state == CircuitState.HALF_OPEN and self.success_count >= self.half_open_max_calls:
                raise CircuitBreakerOpen("Testing in progress")
        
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
                    self.state = CircuitState.CLOSED
                    self.failure_count = 0
            else:
                self.failure_count = max(0, self.failure_count - 1)
    
    def _on_failure(self):
        with self._lock:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.state == CircuitState.HALF_OPEN:
                self.state = CircuitState.OPEN
            elif self.failure_count >= self.failure_threshold:
                self.state = CircuitState.OPEN

# Decorator usage
def circuit_breaker(breaker: CircuitBreaker):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            return breaker.call(func, *args, **kwargs)
        return wrapper
    return decorator

# Bulkhead pattern (resource isolation)
class Bulkhead:
    """Limits concurrent operations per service"""
    
    def __init__(self, max_concurrent: int, max_queue: int = 100):
        self.semaphore = threading.Semaphore(max_concurrent)
        self.queue_size = max_queue
        self.current_queue = 0
        self._lock = threading.Lock()
    
    def execute(self, func: Callable, *args, **kwargs) -> Any:
        with self._lock:
            if self.current_queue >= self.queue_size:
                raise BulkheadFull("Too many requests queued")
            self.current_queue += 1
        
        try:
            acquired = self.semaphore.acquire(timeout=5.0)
            if not acquired:
                raise TimeoutError("Could not acquire resource")
            
            try:
                return func(*args, **kwargs)
            finally:
                self.semaphore.release()
        finally:
            with self._lock:
                self.current_queue -= 1

# Retry with exponential backoff
def retry(max_attempts: int = 3, 
          base_delay: float = 1.0,
          max_delay: float = 60.0,
          exceptions: tuple = (Exception,)):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_attempts - 1:
                        raise
                    
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    # Add jitter
                    delay = delay * (0.5 + random.random())
                    time.sleep(delay)
        return wrapper
    return decorator

# Django middleware integration
class ResilienceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.breakers = {
            'payment': CircuitBreaker(failure_threshold=3),
            'inventory': CircuitBreaker(failure_threshold=5),
        }
        self.bulkheads = {
            'api': Bulkhead(max_concurrent=100),
        }
    
    def __call__(self, request):
        # Apply bulkhead to API endpoints
        if request.path.startswith('/api/'):
            return self.bulkheads['api'].execute(
                self._process_request, request
            )
        return self._process_request(request)
    
    def _process_request(self, request):
        return self.get_response(request)