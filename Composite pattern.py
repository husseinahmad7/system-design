"""
Composite & Bridge Patterns
Topics:
Composite pattern for tree structures (categories, org charts)
Bridge pattern for separating abstraction from implementation
Flyweight pattern for memory optimization
Django MPTT for hierarchical data
Code Lab: Composite Pattern for CMS
"""
# cms_components.py
from abc import ABC, abstractmethod
from typing import List, Optional
from django.db import models

class Component(ABC):
    """Component interface"""
    
    @abstractmethod
    def render(self) -> str: pass
    
    @abstractmethod
    def get_weight(self) -> int: pass  # For caching/optimization
    
    @abstractmethod
    def accept(self, visitor: 'ComponentVisitor') -> None: pass

class Leaf(Component):
    """Base class for content blocks"""
    
    def __init__(self, title: str, content: str):
        self.title = title
        self.content = content
    
    def render(self) -> str:
        return f"<div class='block'><h3>{self.title}</h3><p>{self.content}</p></div>"
    
    def get_weight(self) -> int:
        return len(self.content)
    
    def accept(self, visitor: 'ComponentVisitor') -> None:
        visitor.visit_leaf(self)

class Composite(Component):
    """Container for other components"""
    
    def __init__(self, name: str):
        self.name = name
        self._children: List[Component] = []
        self._parent: Optional[Composite] = None
    
    def add(self, component: Component) -> None:
        if isinstance(component, Composite):
            component._parent = self
        self._children.append(component)
    
    def remove(self, component: Component) -> None:
        self._children.remove(component)
    
    def render(self) -> str:
        children_html = "".join(child.render() for child in self._children)
        return f"<section class='{self.name}'>{children_html}</section>"
    
    def get_weight(self) -> int:
        return sum(child.get_weight() for child in self._children)
    
    def accept(self, visitor: 'ComponentVisitor') -> None:
        visitor.visit_composite(self)
        for child in self._children:
            child.accept(visitor)

# Bridge pattern for rendering engines
class RenderEngine(ABC):
    """Implementation interface"""
    
    @abstractmethod
    def render_heading(self, text: str, level: int) -> str: pass
    
    @abstractmethod
    def render_paragraph(self, text: str) -> str: pass
    
    @abstractmethod
    def render_image(self, src: str, alt: str) -> str: pass

class HTMLRenderEngine(RenderEngine):
    def render_heading(self, text: str, level: int) -> str:
        return f"<h{level}>{text}</h{level}>"
    
    def render_paragraph(self, text: str) -> str:
        return f"<p>{text}</p>"
    
    def render_image(self, src: str, alt: str) -> str:
        return f'<img src="{src}" alt="{alt}" />'

class MarkdownRenderEngine(RenderEngine):
    def render_heading(self, text: str, level: int) -> str:
        return f"{'#' * level} {text}"
    
    def render_paragraph(self, text: str) -> str:
        return f"\n{text}\n"
    
    def render_image(self, src: str, alt: str) -> str:
        return f"![{alt}]({src})"

class ContentBlock:
    """Abstraction"""
    
    def __init__(self, engine: RenderEngine):
        self._engine = engine
    
    def set_engine(self, engine: RenderEngine) -> None:
        self._engine = engine
    
    def render(self) -> str:
        raise NotImplementedError

class Article(ContentBlock):
    def __init__(self, title: str, body: str, engine: RenderEngine):
        super().__init__(engine)
        self.title = title
        self.body = body
    
    def render(self) -> str:
        return (
            self._engine.render_heading(self.title, 1) +
            self._engine.render_paragraph(self.body)
        )

# Django Model with Composite pattern
class PageNode(MPTTModel):
    """Django MPTT for tree structure"""
    name = models.CharField(max_length=100)
    parent = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    content_type = models.CharField(max_length=20)  # 'section', 'article', 'widget'
    content_json = models.JSONField(default=dict)
    
    def to_component(self) -> Component:
        """Convert model to Composite pattern object"""
        if self.content_type == 'section':
            composite = Composite(self.name)
            for child in self.get_children():
                composite.add(child.to_component())
            return composite
        else:
            return Leaf(self.name, self.content_json.get('text', ''))