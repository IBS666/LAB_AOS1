
from sqlalchemy import Column, Integer, String, Float, CheckConstraint
from spyne import ComplexModel, Integer32, Unicode, Double
from .database import Base


# Modèle SQLAlchemy (pour DB)
class ProductDB(Base):
    
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=0)
    price = Column(Float, nullable=False, default=0.0)
    
    __table_args__ = (
        CheckConstraint('quantity >= 0', name='check_quantity_positive'),
        CheckConstraint('price >= 0', name='check_price_positive'),
    )


# Modèle Spyne (pour SOAP/XML)
class ProductSOAP(ComplexModel):
    """
    Modèle SOAP pour sérialisation XML
    Spyne l'utilise pour générer le WSDL automatiquement
    """
    __namespace__ = 'product.service'
    
    id = Integer32
    name = Unicode
    quantity = Integer32
    price = Double
    
    @classmethod
    def from_db(cls, db_product):
        """Convertit un ProductDB en ProductSOAP"""
        if not db_product:
            return None
        
        return cls(
            id=db_product.id,
            name=db_product.name,
            quantity=db_product.quantity,
            price=db_product.price
        )
    
    def to_db(self):
        """Convertit un ProductSOAP en ProductDB"""
        return ProductDB(
            id=self.id,
            name=self.name,
            quantity=self.quantity,
            price=self.price
        )