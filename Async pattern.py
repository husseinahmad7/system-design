"""
Async Patterns & Django Channels
Topics:
Async repository pattern
Iterator pattern for large datasets
Mediator pattern for microservices communication
CQRS (Command Query Responsibility Segregation)
Code Lab: CQRS with Django
"""
# cqrs.py
from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Dict, Any
from dataclasses import dataclass
from asgiref.sync import sync_to_async
import asyncio
from channels.layers import get_channel_layer

T = TypeVar('T')

# Command Side
class Command(ABC):
    @property
    @abstractmethod
    def command_type(self) -> str: pass

@dataclass
class CreateOrderCommand(Command):
    customer_id: int
    items: List[Dict[str, Any]]
    shipping_address: Dict[str, str]
    
    @property
    def command_type(self) -> str:
        return "create_order"

class CommandHandler(ABC, Generic[T]):
    @abstractmethod
    async def handle(self, command: T) -> Any: pass

class CreateOrderHandler(CommandHandler[CreateOrderCommand]):
    def __init__(self, order_repo, event_bus):
        self.order_repo = order_repo
        self.event_bus = event_bus
    
    async def handle(self, command: CreateOrderCommand) -> Order:
        # Validate
        if not command.items:
            raise ValueError("Order must have items")
        
        # Create aggregate
        order = Order(
            customer_id=command.customer_id,
            status='pending'
        )
        
        for item in command.items:
            order.add_item(item['sku'], item['quantity'], item['price'])
        
        # Persist
        await self.order_repo.save(order)
        
        # Publish event
        await self.event_bus.publish(OrderCreated(
            order_id=order.id,
            customer_id=order.customer_id,
            total=order.total
        ))
        
        return order

# Query Side (Read Model)
class OrderReadModel(models.Model):
    """Optimized for queries, denormalized"""
    order_id = models.CharField(max_length=50, primary_key=True)
    customer_name = models.CharField(max_length=100)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20)
    item_count = models.IntegerField()
    created_at = models.DateTimeField()
    
    class Meta:
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['customer_name']),
        ]

class OrderQueryService:
    """Optimized read operations"""
    
    async def get_order_summary(self, order_id: str) -> Dict:
        # Uses read model, no joins needed
        order = await OrderReadModel.objects.aget(order_id=order_id)
        return {
            'id': order.order_id,
            'customer': order.customer_name,
            'total': order.total_amount,
            'status': order.status
        }
    
    async def search_orders(self, filters: Dict) -> List[Dict]:
        queryset = OrderReadModel.objects.all()
        
        if filters.get('status'):
            queryset = queryset.filter(status=filters['status'])
        if filters.get('min_amount'):
            queryset = queryset.filter(total_amount__gte=filters['min_amount'])
        
        return [o async for o in queryset.values()]

# Event Bus (Mediator pattern)
class EventBus:
    """Mediator for async communication"""
    
    def __init__(self):
        self._handlers: Dict[str, List[callable]] = {}
        self._channel_layer = get_channel_layer()
    
    def subscribe(self, event_type: str, handler: callable) -> None:
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    async def publish(self, event: Any) -> None:
        event_type = event.__class__.__name__
        
        # In-process handlers
        handlers = self._handlers.get(event_type, [])
        await asyncio.gather(*[h(event) for h in handlers], return_exceptions=True)
        
        # Broadcast to other services via Channels
        await self._channel_layer.group_send(
            f"events:{event_type}",
            {
                "type": "event.received",
                "event": event.to_dict()
            }
        )

# Projection (Event Handler)
class OrderProjection:
    """Updates read model based on events"""
    
    def __init__(self):
        self.event_bus = EventBus()
        self.event_bus.subscribe('OrderCreated', self.handle_created)
        self.event_bus.subscribe('OrderPaid', self.handle_paid)
    
    async def handle_created(self, event: OrderCreated) -> None:
        await OrderReadModel.objects.acreate(
            order_id=event.order_id,
            customer_id=event.customer_id,
            total_amount=event.total,
            status='pending',
            created_at=timezone.now()
        )
    
    async def handle_paid(self, event: OrderPaid) -> None:
        await OrderReadModel.objects.filter(
            order_id=event.order_id
        ).aupdate(status='paid')

# Async Repository
class AsyncOrderRepository:
    def __init__(self):
        self.cache = caches['orders']
    
    async def save(self, order: Order) -> None:
        # Write to database
        await sync_to_async(order.save)()
        
        # Update cache
        await self.cache.aset(
            f"order:{order.id}",
            order.to_dict(),
            timeout=3600
        )
    
    async def get_by_id(self, order_id: int) -> Optional[Order]:
        # Try cache first
        cached = await self.cache.aget(f"order:{order_id}")
        if cached:
            return Order.from_dict(cached)
        
        # Fallback to DB
        try:
            order = await Order.objects.aget(id=order_id)
            await self.cache.aset(f"order:{order_id}", order.to_dict())
            return order
        except Order.DoesNotExist:
            return None