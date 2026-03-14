"""
Topics:
Custom model managers as Factories
Repository pattern abstraction over Django ORM
Unit of Work pattern for transactions
Query Object pattern for complex queries
Code Lab: Repository Pattern Implementation
"""

# repositories.py
from typing import TypeVar, Generic, List, Optional, Type
from django.db import transaction
from django.db.models import Model, QuerySet
from abc import ABC, abstractmethod

T = TypeVar('T', bound=Model)

class IRepository(ABC, Generic[T]):
    """Generic repository interface"""
    
    @abstractmethod
    def get(self, id: int) -> Optional[T]: pass
    
    @abstractmethod
    def get_all(self) -> List[T]: pass
    
    @abstractmethod
    def find(self, **criteria) -> List[T]: pass
    
    @abstractmethod
    def add(self, entity: T) -> T: pass
    
    @abstractmethod
    def update(self, entity: T) -> T: pass
    
    @abstractmethod
    def delete(self, id: int) -> None: pass

class DjangoRepository(IRepository[T], Generic[T]):
    """Concrete implementation using Django ORM"""
    
    def __init__(self, model_class: Type[T]):
        self.model_class = model_class
        self._queryset: Optional[QuerySet] = None
    
    @property
    def queryset(self) -> QuerySet:
        return self._queryset or self.model_class.objects.all()
    
    def with_queryset(self, queryset: QuerySet) -> 'DjangoRepository[T]':
        """Fluent interface for custom querysets"""
        new_repo = DjangoRepository(self.model_class)
        new_repo._queryset = queryset
        return new_repo
    
    def get(self, id: int) -> Optional[T]:
        try:
            return self.queryset.get(pk=id)
        except self.model_class.DoesNotExist:
            return None
    
    def get_all(self) -> List[T]:
        return list(self.queryset.all())
    
    def find(self, **criteria) -> List[T]:
        return list(self.queryset.filter(**criteria))
    
    @transaction.atomic
    def add(self, entity: T) -> T:
        entity.save()
        return entity
    
    @transaction.atomic
    def update(self, entity: T) -> T:
        entity.save()
        return entity
    
    @transaction.atomic
    def delete(self, id: int) -> None:
        self.model_class.objects.filter(pk=id).delete()

# Specification Pattern for complex queries
class Specification(ABC):
    """Specification pattern for query criteria"""
    
    @abstractmethod
    def to_query(self) -> dict: pass
    
    def __and__(self, other: 'Specification') -> 'AndSpecification':
        return AndSpecification(self, other)
    
    def __or__(self, other: 'Specification') -> 'OrSpecification':
        return OrSpecification(self, other)

class AndSpecification(Specification):
    def __init__(self, left: Specification, right: Specification):
        self.left = left
        self.right = right
    
    def to_query(self) -> dict:
        # Merge Q objects for complex queries
        from django.db.models import Q
        return Q(**self.left.to_query()) & Q(**self.right.to_query())

class ActiveUserSpec(Specification):
    def to_query(self) -> dict:
        return {'is_active': True}

class PremiumUserSpec(Specification):
    def to_query(self) -> dict:
        return {'profile__is_premium': True}

# Usage in views
class UserViewSet(viewsets.ViewSet):
    def __init__(self):
        self.repo = DjangoRepository(User).with_queryset(
            User.objects.select_related('profile')
        )
    
    def list(self, request):
        spec = ActiveUserSpec() & PremiumUserSpec()
        users = self.repo.find(**spec.to_query())
        return Response([u.username for u in users])