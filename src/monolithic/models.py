
from sqlalchemy import Column, Integer, String, Float, CheckConstraint
from .database import Base


class Product(Base):
    
    __tablename__ = "products"
    
    # Colonnes
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=0)
    price = Column(Float, nullable=False, default=0.0)
    
    # Contraintes de validation au niveau DB
    __table_args__ = (
        CheckConstraint('quantity >= 0', name='check_quantity_positive'),
        CheckConstraint('price >= 0', name='check_price_positive'),
    )
    
    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', qty={self.quantity}, price={self.price})>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "quantity": self.quantity,
            "price": self.price
        }