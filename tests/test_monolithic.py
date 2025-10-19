
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from monolithic.database import Base
from monolithic.models import Product
from monolithic.crud import ProductCRUD


# Base de données en mémoire pour les tests
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture
def test_db():
    """Crée une base de données de test"""
    engine = create_engine(TEST_DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    
    TestSession = sessionmaker(bind=engine)
    session = TestSession()
    
    yield session
    
    session.close()


def test_create_product(test_db):
    """Test de création d'un produit"""
    crud = ProductCRUD()
    
    product = crud.create_product(test_db, "Laptop", 10, 1200.0)
    
    assert product.id is not None
    assert product.name == "Laptop"
    assert product.quantity == 10
    assert product.price == 1200.0


def test_create_product_negative_quantity(test_db):
    """Test de validation: quantité négative"""
    crud = ProductCRUD()
    
    with pytest.raises(ValueError, match="quantité ne peut pas être négative"):
        crud.create_product(test_db, "Test", -5, 100.0)


def test_create_product_negative_price(test_db):
    """Test de validation: prix négatif"""
    crud = ProductCRUD()
    
    with pytest.raises(ValueError, match="prix ne peut pas être négatif"):
        crud.create_product(test_db, "Test", 10, -50.0)


def test_get_product(test_db):
    """Test de récupération d'un produit"""
    crud = ProductCRUD()
    
    # Créer un produit
    created = crud.create_product(test_db, "Mouse", 50, 25.0)
    
    # Récupérer le produit
    retrieved = crud.get_product(test_db, created.id)
    
    assert retrieved is not None
    assert retrieved.id == created.id
    assert retrieved.name == "Mouse"


def test_get_nonexistent_product(test_db):
    """Test de récupération d'un produit inexistant"""
    crud = ProductCRUD()
    
    product = crud.get_product(test_db, 99999)
    
    assert product is None


def test_get_all_products(test_db):
    """Test de récupération de tous les produits"""
    crud = ProductCRUD()
    
    # Créer plusieurs produits
    crud.create_product(test_db, "Product1", 10, 100.0)
    crud.create_product(test_db, "Product2", 20, 200.0)
    crud.create_product(test_db, "Product3", 30, 300.0)
    
    # Récupérer tous
    products = crud.get_all_products(test_db)
    
    assert len(products) == 3


def test_update_product(test_db):
    """Test de mise à jour d'un produit"""
    crud = ProductCRUD()
    
    # Créer
    product = crud.create_product(test_db, "Keyboard", 15, 75.0)
    
    # Modifier
    updated = crud.update_product(
        test_db, product.id, 
        name="Gaming Keyboard", 
        quantity=20, 
        price=150.0
    )
    
    assert updated.name == "Gaming Keyboard"
    assert updated.quantity == 20
    assert updated.price == 150.0


def test_update_partial(test_db):
    """Test de mise à jour partielle"""
    crud = ProductCRUD()
    
    product = crud.create_product(test_db, "Monitor", 5, 300.0)
    
    # Modifier seulement le prix
    updated = crud.update_product(test_db, product.id, price=350.0)
    
    assert updated.name == "Monitor"  # Inchangé
    assert updated.quantity == 5  # Inchangé
    assert updated.price == 350.0  # Modifié


def test_delete_product(test_db):
    """Test de suppression d'un produit"""
    crud = ProductCRUD()
    
    product = crud.create_product(test_db, "Headset", 25, 80.0)
    
    # Supprimer
    success = crud.delete_product(test_db, product.id)
    
    assert success is True
    
    # Vérifier qu'il n'existe plus
    deleted = crud.get_product(test_db, product.id)
    assert deleted is None


def test_delete_nonexistent(test_db):
    """Test de suppression d'un produit inexistant"""
    crud = ProductCRUD()
    
    success = crud.delete_product(test_db, 99999)
    
    assert success is False


def test_search_products(test_db):
    """Test de recherche de produits"""
    crud = ProductCRUD()
    
    crud.create_product(test_db, "Gaming Laptop", 5, 1500.0)
    crud.create_product(test_db, "Office Laptop", 10, 800.0)
    crud.create_product(test_db, "Gaming Mouse", 30, 50.0)
    
    # Rechercher "laptop"
    results = crud.search_products(test_db, "laptop")
    
    assert len(results) == 2
    assert all("laptop" in p.name.lower() for p in results)