
from sqlalchemy.orm import Session
from .models import Product
from typing import List, Optional


class ProductCRUD:
    """Classe gérant toutes les opérations CRUD sur les produits"""
    
    @staticmethod
    def create_product(db: Session, name: str, quantity: int, price: float) -> Product:
        
        # Validation côté Python
        if quantity < 0:
            raise ValueError("La quantité ne peut pas être négative")
        if price < 0:
            raise ValueError("Le prix ne peut pas être négatif")
        
        # Création de l'objet
        product = Product(name=name, quantity=quantity, price=price)
        
        # Ajout à la session et commit
        db.add(product)
        db.commit()
        db.refresh(product)  # Récupère l'ID généré
        
        return product
    
    @staticmethod
    def get_product(db: Session, product_id: int) -> Optional[Product]:
        
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def get_all_products(db: Session) -> List[Product]:
        
        return db.query(Product).all()
    
    @staticmethod
    def update_product(
        db: Session, 
        product_id: int, 
        name: Optional[str] = None,
        quantity: Optional[int] = None,
        price: Optional[float] = None
    ) -> Optional[Product]:
        
        product = db.query(Product).filter(Product.id == product_id).first()
        
        if not product:
            return None
        
        # Validation
        if quantity is not None and quantity < 0:
            raise ValueError("La quantité ne peut pas être négative")
        if price is not None and price < 0:
            raise ValueError("Le prix ne peut pas être négatif")
        
        # Mise à jour des champs modifiés
        if name is not None:
            product.name = name
        if quantity is not None:
            product.quantity = quantity
        if price is not None:
            product.price = price
        
        db.commit()
        db.refresh(product)
        
        return product
    
    @staticmethod
    def delete_product(db: Session, product_id: int) -> bool:
        
        product = db.query(Product).filter(Product.id == product_id).first()
        
        if not product:
            return False
        
        db.delete(product)
        db.commit()
        
        return True
    
    @staticmethod
    def search_products(db: Session, name_filter: str) -> List[Product]:
        
        return db.query(Product).filter(
            Product.name.ilike(f"%{name_filter}%")
        ).all()