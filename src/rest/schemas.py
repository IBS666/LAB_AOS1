
from pydantic import BaseModel, Field, field_validator
from typing import Optional


class ProductBase(BaseModel):
    """Schéma de base partagé"""
    name: str = Field(..., min_length=1, max_length=200, description="Nom du produit")
    quantity: int = Field(..., ge=0, description="Quantité en stock (>= 0)")
    price: float = Field(..., ge=0.0, description="Prix unitaire (>= 0)")
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        """Valide que le nom n'est pas vide après strip"""
        if not v.strip():
            raise ValueError('Le nom ne peut pas être vide')
        return v.strip()


class ProductCreate(ProductBase):
    
    pass


class ProductUpdate(BaseModel):
    """
    Schéma pour mettre à jour un produit (PUT /products/{id})
    Tous les champs sont optionnels pour permettre mise à jour partielle
    """
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    quantity: Optional[int] = Field(None, ge=0)
    price: Optional[float] = Field(None, ge=0.0)
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError('Le nom ne peut pas être vide')
        return v.strip() if v else None


class ProductResponse(ProductBase):
    """
    Schéma pour les réponses (GET)
    Inclut l'ID généré par la DB
    """
    id: int = Field(..., description="Identifiant unique")
    
    class Config:
        """Configuration Pydantic"""
        from_attributes = True  # Permet conversion depuis SQLAlchemy models


class ProductList(BaseModel):
    """Schéma pour liste paginée (future amélioration)"""
    total: int
    products: list[ProductResponse]


class MessageResponse(BaseModel):
    """Réponse générique pour messages"""
    message: str
    status: str = "success"


class ErrorResponse(BaseModel):
    """Schéma pour erreurs standardisées"""
    detail: str
    status: str = "error"