"""
Architectural Patterns & Scale
Week 9-10: Microservices & Domain-Driven Design
Topics:
Domain-Driven Design (DDD) tactical patterns
Hexagonal Architecture (Ports & Adapters)
Saga pattern for distributed transactions
API Gateway pattern
Code Lab: Hexagonal Architecture in Django
"""
# domain/order.py
from dataclasses import dataclass, field
from typing import List
from decimal import Decimal
from uuid import UUID, uuid4

@dataclass
class OrderLine:
    sku: str
    quantity: int
    price: Decimal
    
    @property
    def total(self) -> Decimal:
        return self.price * self.quantity

@dataclass
class Order:
    customer_id: UUID
    lines: List[OrderLine] = field(default_factory=list)
    id: UUID = field(default_factory=uuid4)
    status: str = "pending"
    
    def add_line(self, line: OrderLine) -> None:
        self.lines.append(line)
    
    @property
    def total(self) -> Decimal:
        return sum(line.total for line in self.lines)
    
    def pay(self) -> None:
        if self.status != "pending":
            raise ValueError("Order already processed")
        self.status = "paid"

# ports/repositories.py (Interface)
from abc import ABC, abstractmethod
from typing import Optional

class OrderRepository(ABC):
    @abstractmethod
    def add(self, order: Order) -> None: pass
    
    @abstractmethod
    def get(self, id: UUID) -> Optional[Order]: pass
    
    @abstractmethod
    def update(self, order: Order) -> None: pass

# adapters/repository.py (Implementation)
from django.db import models

class OrderModel(models.Model):
    id = models.UUIDField(primary_key=True)
    customer_id = models.UUIDField()
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

class OrderLineModel(models.Model):
    order = models.ForeignKey(OrderModel, related_name='lines', on_delete=models.CASCADE)
    sku = models.CharField(max_length=50)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

class DjangoOrderRepository(OrderRepository):
    def add(self, order: Order) -> None:
        with transaction.atomic():
            model = OrderModel.objects.create(
                id=order.id,
                customer_id=order.customer_id,
                status=order.status
            )
            for line in order.lines:
                OrderLineModel.objects.create(
                    order=model,
                    sku=line.sku,
                    quantity=line.quantity,
                    price=line.price
                )
            # Publish domain event
            self._publish_event(OrderCreatedEvent(order.id))
    
    def get(self, id: UUID) -> Optional[Order]:
        try:
            model = OrderModel.objects.prefetch_related('lines').get(id=id)
            return self._to_domain(model)
        except OrderModel.DoesNotExist:
            return None
    
    def _to_domain(self, model: OrderModel) -> Order:
        return Order(
            id=model.id,
            customer_id=model.customer_id,
            status=model.status,
            lines=[
                OrderLine(sku=l.sku, quantity=l.quantity, price=l.price)
                for l in model.lines.all()
            ]
        )

# services/commands.py (Application Layer)
class OrderService:
    def __init__(self, repo: OrderRepository, event_bus):
        self.repo = repo
        self.event_bus = event_bus
    
    def create_order(self, customer_id: UUID, items: List[dict]) -> Order:
        order = Order(customer_id=customer_id)
        
        for item in items:
            order.add_line(OrderLine(
                sku=item['sku'],
                quantity=item['qty'],
                price=Decimal(item['price'])
            ))
        
        self.repo.add(order)
        return order
    
    def pay_order(self, order_id: UUID, payment_details: dict) -> None:
        order = self.repo.get(order_id)
        if not order:
            raise OrderNotFound(order_id)
        
        # Integration with payment adapter
        payment_gateway = PaymentGatewayAdapter()
        payment_gateway.charge(order.total, payment_details)
        
        order.pay()
        self.repo.update(order)

# api/views.py (Interface Layer)
class OrderViewSet(viewsets.ViewSet):
    def __init__(self):
        self.service = OrderService(
            repo=DjangoOrderRepository(),
            event_bus=RedisEventBus()
        )
    
    def create(self, request):
        try:
            order = self.service.create_order(
                customer_id=request.data['customer_id'],
                items=request.data['items']
            )
            return Response({'id': str(order.id)}, status=201)
        except InvalidOrder as e:
            return Response({'error': str(e)}, status=400)