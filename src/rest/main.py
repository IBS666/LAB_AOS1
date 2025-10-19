"""
API REST avec FastAPI pour gestion des produits
FastAPI génère automatiquement la documentation OpenAPI (Swagger)
"""
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .database import get_db, init_db
from .models import Product
from .schemas import (
    ProductCreate, ProductUpdate, ProductResponse, 
    MessageResponse, ErrorResponse
)

# Initialisation de l'application
app = FastAPI(
    title="Inventory Management API",
    description="API REST pour gestion d'inventaire de produits",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc alternative
)


@app.on_event("startup")
def startup_event():
    """Initialise la DB au démarrage"""
    init_db()


# ========== ENDPOINTS CRUD ==========

@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un produit",
    tags=["Products"]
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    
    try:
        # Créer l'objet Product
        db_product = Product(
            name=product_data.name,
            quantity=product_data.quantity,
            price=product_data.price
        )
        
        # Sauvegarder
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        
        return db_product
    
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la création: {str(e)}"
        )


@app.get(
    "/products/{product_id}",
    response_model=ProductResponse,
    summary="Récupérer un produit",
    tags=["Products"],
    responses={
        404: {"model": ErrorResponse, "description": "Produit non trouvé"}
    }
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit {product_id} introuvable"
        )
    
    return product


@app.get(
    "/products",
    response_model=List[ProductResponse],
    summary="Lister tous les produits",
    tags=["Products"]
)
def get_all_products(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Récupère la liste de tous les produits avec pagination.
    
    Args:
        skip: Nombre de produits à ignorer (défaut: 0)
        limit: Nombre maximum de produits à retourner (défaut: 100)
    
    Returns:
        Liste des produits
    """
    products = db.query(Product).offset(skip).limit(limit).all()
    return products


@app.put(
    "/products/{product_id}",
    response_model=ProductResponse,
    summary="Mettre à jour un produit",
    tags=["Products"],
    responses={
        404: {"model": ErrorResponse, "description": "Produit non trouvé"}
    }
)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):
    """
    Met à jour un produit existant.
    
    Seuls les champs fournis seront modifiés (mise à jour partielle).
    
    Args:
        product_id: ID du produit à modifier
        product_data: Nouvelles valeurs (tous optionnels)
    
    Returns:
        Produit modifié
    """
    # Récupérer le produit
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit {product_id} introuvable"
        )
    
    # Mettre à jour uniquement les champs fournis
    update_data = product_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(product, field, value)
    
    try:
        db.commit()
        db.refresh(product)
        return product
    
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour: {str(e)}"
        )


@app.delete(
    "/products/{product_id}",
    response_model=MessageResponse,
    summary="Supprimer un produit",
    tags=["Products"],
    responses={
        404: {"model": ErrorResponse, "description": "Produit non trouvé"}
    }
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    """
    Supprime un produit de l'inventaire.
    
    Args:
        product_id: ID du produit à supprimer
    
    Returns:
        Message de confirmation
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit {product_id} introuvable"
        )
    
    try:
        db.delete(product)
        db.commit()
        
        return MessageResponse(
            message=f"Produit {product_id} supprimé avec succès"
        )
    
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la suppression: {str(e)}"
        )


# ========== ENDPOINTS SUPPLÉMENTAIRES ==========

@app.get(
    "/",
    summary="Page d'accueil",
    tags=["General"]
)
def root():
    """Page d'accueil de l'API"""
    return {
        "message": "Bienvenue sur l'API Inventory Management",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "create": "POST /products",
            "read_one": "GET /products/{id}",
            "read_all": "GET /products",
            "update": "PUT /products/{id}",
            "delete": "DELETE /products/{id}"
        }
    }


@app.get(
    "/health",
    summary="Vérification de santé",
    tags=["General"]
)
def health_check(db: Session = Depends(get_db)):
    """
    Vérifie que l'API et la base de données fonctionnent
    """
    try:
        # Test de connexion DB
        db.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database error: {str(e)}"
        )


# ========== LANCEMENT ==========

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Démarrage de l'API REST...")
    print("📄 Documentation Swagger: http://localhost:8000/docs")
    print("📄 Documentation ReDoc: http://localhost:8000/redoc")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # Auto-reload en développement
    )