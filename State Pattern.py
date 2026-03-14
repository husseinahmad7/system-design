"""
Observer, Strategy & State Patterns
Topics:
Observer pattern with Django signals
Strategy pattern for algorithms
State pattern for workflow management
Template Method for processing pipelines
Code Lab: State Machine for Order Processing
"""
# state_machine.py
from abc import ABC, abstractmethod
from typing import Type, Optional
from django.db import models, transaction
from django.utils import timezone

class OrderState(ABC):
    """State interface"""
    
    def __init__(self, order: 'Order'):
        self.order = order
    
    @abstractmethod
    def process_payment(self, amount: float) -> None: pass
    
    @abstractmethod
    def ship(self, tracking_number: str) -> None: pass
    
    @abstractmethod
    def cancel(self, reason: str) -> None: pass
    
    @abstractmethod
    def refund(self) -> None: pass
    
    @property
    @abstractmethod
    def name(self) -> str: pass

class PendingState(OrderState):
    name = "pending"
    
    def process_payment(self, amount: float) -> None:
        with transaction.atomic():
            self.order.paid_amount = amount
            self.order.paid_at = timezone.now()
            self.order.transition_to(PaidState)
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidTransition("Cannot ship unpaid order")
    
    def cancel(self, reason: str) -> None:
        self.order.cancellation_reason = reason
        self.order.transition_to(CancelledState)
    
    def refund(self) -> None:
        raise InvalidTransition("No payment to refund")

class PaidState(OrderState):
    name = "paid"
    
    def process_payment(self, amount: float) -> None:
        raise InvalidTransition("Already paid")
    
    def ship(self, tracking_number: str) -> None:
        self.order.tracking_number = tracking_number
        self.order.shipped_at = timezone.now()
        self.order.transition_to(ShippedState)
    
    def cancel(self, reason: str) -> None:
        # Auto-refund on cancel
        self.refund()
        self.order.cancellation_reason = reason
        self.order.transition_to(CancelledState)
    
    def refund(self) -> None:
        # Integration with payment gateway
        PaymentGateway.refund(self.order.transaction_id)
        self.order.transition_to(RefundedState)

class ShippedState(OrderState):
    name = "shipped"
    
    def process_payment(self, amount: float) -> None:
        raise InvalidTransition("Already paid and shipped")
    
    def ship(self, tracking_number: str) -> None:
        raise InvalidTransition("Already shipped")
    
    def cancel(self, reason: str) -> None:
        raise InvalidTransition("Cannot cancel shipped order")
    
    def refund(self) -> None:
        # Return process initiated
        self.order.transition_to(ReturnedState)

class Order(models.Model):
    """Context class with state management"""
    STATE_CLASSES = {
        'pending': PendingState,
        'paid': PaidState,
        'shipped': ShippedState,
        'cancelled': CancelledState,
        'refunded': RefundedState,
        'returned': ReturnedState,
    }
    
    status = models.CharField(max_length=20, default='pending')
    # ... other fields ...
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._state: Optional[OrderState] = None
    
    @property
    def state(self) -> OrderState:
        if self._state is None:
            state_class = self.STATE_CLASSES.get(self.status)
            if state_class:
                self._state = state_class(self)
        return self._state
    
    def transition_to(self, new_state_class: Type[OrderState]) -> None:
        old_status = self.status
        self.status = new_state_class.name
        self._state = new_state_class(self)
        self.save()
        
        # Observer notification
        OrderStateChanged.send(
            sender=self.__class__,
            order=self,
            old_status=old_status,
            new_status=self.status
        )
    
    # Delegate to state
    def process_payment(self, amount: float) -> None:
        self.state.process_payment(amount)
    
    def ship(self, tracking_number: str) -> None:
        self.state.ship(tracking_number)
    
    def cancel(self, reason: str) -> None:
        self.state.cancel(reason)

# Strategy Pattern for discount calculation
class DiscountStrategy(ABC):
    @abstractmethod
    def calculate_discount(self, order: Order) -> float: pass

class PercentageDiscount(DiscountStrategy):
    def __init__(self, percent: float):
        self.percent = percent
    
    def calculate_discount(self, order: Order) -> float:
        return order.subtotal * (self.percent / 100)

class BuyXGetYDiscount(DiscountStrategy):
    def __init__(self, x: int, y: int, applicable_skus: list):
        self.x = x
        self.y = y
        self.applicable_skus = applicable_skus
    
    def calculate_discount(self, order: Order) -> float:
        # Complex logic for BOGO
        pass

class DiscountEngine:
    """Context for strategy"""
    
    def __init__(self):
        self._strategies: List[DiscountStrategy] = []
    
    def add_strategy(self, strategy: DiscountStrategy) -> None:
        self._strategies.append(strategy)
    
    def apply_best_discount(self, order: Order) -> float:
        if not self._strategies:
            return 0
        
        discounts = [s.calculate_discount(order) for s in self._strategies]
        best_discount = max(discounts)
        
        # Apply strategy
        order.discount = best_discount
        order.applied_strategy = self._strategies[discounts.index(best_discount)].__class__.__name__
        return best_discount