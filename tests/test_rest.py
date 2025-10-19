"""
Tests pour l'API REST (Part 3)
Version corrigée avec création des tables
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

from rest.main import app
from rest.database import Base, get_db
from rest.models import Product

# ============ CONFIGURATION ============

# Base de données SQLite en mémoire pour les tests
TEST_DATABASE_URL = "sqlite:///:memory:"

# Créer le moteur de test
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite + threading
)

# Créer la session de test
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# ============ FIXTURES ============

@pytest.fixture
def test_db():
    """
    Fixture : Crée les tables avant le test, les supprime après
    """
    # Créer TOUTES les tables
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    
    yield db
    
    # Cleanup
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(test_db: Session):
    """
    Fixture : Crée un client de test avec DB de test
    """
    # Override la dépendance get_db
    def override_get_db():
        yield test_db
    
    app.dependency_overrides[get_db] = override_get_db
    
    # Créer le client
    client = TestClient(app)
    
    yield client
    
    # Cleanup
    app.dependency_overrides.clear()


# ============ TESTS ============

class TestGeneral:
    """Tests généraux"""
    
    def test_root_endpoint(self, client):
        """✅ Test: Page d'accueil"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data
    
    def test_health_check(self, client):
        """✅ Test: Health check"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"


class TestCreateProduct:
    """Tests de création de produits"""
    
    def test_create_product_success(self, client):
        """✅ Test: Créer un produit valide"""
        product_data = {
            "name": "Test Laptop",
            "quantity": 10,
            "price": 999.99
        }
        
        response = client.post("/products", json=product_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Laptop"
        assert data["quantity"] == 10
        assert data["price"] == 999.99
        assert "id" in data
        assert data["id"] is not None
    
    def test_create_product_negative_quantity(self, client):
        """❌ Test: Quantité négative"""
        product_data = {
            "name": "Invalid Product",
            "quantity": -5,
            "price": 100.0
        }
        
        response = client.post("/products", json=product_data)
        
        assert response.status_code == 422
    
    def test_create_product_negative_price(self, client):
        """❌ Test: Prix négatif"""
        product_data = {
            "name": "Invalid Product",
            "quantity": 10,
            "price": -50.0
        }
        
        response = client.post("/products", json=product_data)
        
        assert response.status_code == 422
    
    def test_create_product_empty_name(self, client):
        """❌ Test: Nom vide"""
        product_data = {
            "name": "   ",
            "quantity": 10,
            "price": 100.0
        }
        
        response = client.post("/products", json=product_data)
        
        assert response.status_code == 422


class TestGetProduct:
    """Tests de lecture"""
    
    def test_get_product(self, client):
        """✅ Test: Récupérer un produit"""
        # 1. Créer un produit
        create_response = client.post("/products", json={
            "name": "Mouse",
            "quantity": 50,
            "price": 29.99
        })
        product_id = create_response.json()["id"]
        
        # 2. Récupérer le produit
        response = client.get(f"/products/{product_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product_id
        assert data["name"] == "Mouse"
        assert data["quantity"] == 50
        assert data["price"] == 29.99
    
    def test_get_nonexistent_product(self, client):
        """❌ Test: Produit inexistant"""
        response = client.get("/products/99999")
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
    
    def test_get_all_products(self, client):
        """✅ Test: Lister tous les produits"""
        # Créer 3 produits
        client.post("/products", json={"name": "Product1", "quantity": 10, "price": 100.0})
        client.post("/products", json={"name": "Product2", "quantity": 20, "price": 200.0})
        client.post("/products", json={"name": "Product3", "quantity": 30, "price": 300.0})
        
        # Récupérer tous
        response = client.get("/products")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
    
    def test_get_all_products_with_pagination(self, client):
        """✅ Test: Pagination"""
        # Créer 5 produits
        for i in range(5):
            client.post("/products", json={
                "name": f"Product{i}",
                "quantity": i * 10,
                "price": i * 100.0
            })
        
        # Récupérer avec limite
        response = client.get("/products?skip=1&limit=2")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


class TestUpdateProduct:
    """Tests de mise à jour"""
    
    def test_update_product(self, client):
        """✅ Test: Mettre à jour un produit"""
        # 1. Créer
        create_response = client.post("/products", json={
            "name": "Keyboard",
            "quantity": 15,
            "price": 75.0
        })
        product_id = create_response.json()["id"]
        
        # 2. Modifier
        update_data = {
            "name": "Gaming Keyboard",
            "quantity": 20,
            "price": 150.0
        }
        response = client.put(f"/products/{product_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Gaming Keyboard"
        assert data["quantity"] == 20
        assert data["price"] == 150.0
    
    def test_update_product_partial(self, client):
        """✅ Test: Mise à jour partielle"""
        # 1. Créer
        create_response = client.post("/products", json={
            "name": "Monitor",
            "quantity": 5,
            "price": 300.0
        })
        product_id = create_response.json()["id"]
        
        # 2. Modifier seulement le prix
        response = client.put(f"/products/{product_id}", json={"price": 350.0})
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Monitor"  # Inchangé
        assert data["quantity"] == 5  # Inchangé
        assert data["price"] == 350.0  # Modifié
    
    def test_update_nonexistent_product(self, client):
        """❌ Test: Produit inexistant"""
        response = client.put("/products/99999", json={"price": 100.0})
        
        assert response.status_code == 404


class TestDeleteProduct:
    """Tests de suppression"""
    
    def test_delete_product(self, client):
        """✅ Test: Supprimer un produit"""
        # 1. Créer
        create_response = client.post("/products", json={
            "name": "Headset",
            "quantity": 25,
            "price": 80.0
        })
        product_id = create_response.json()["id"]
        
        # 2. Supprimer
        response = client.delete(f"/products/{product_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        
        # 3. Vérifier qu'il n'existe plus
        get_response = client.get(f"/products/{product_id}")
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_product(self, client):
        """❌ Test: Supprimer un produit inexistant"""
        response = client.delete("/products/99999")
        
        assert response.status_code == 404


class TestOpenAPI:
    """Tests de documentation OpenAPI"""
    
    def test_openapi_schema(self, client):
        """✅ Test: Schéma OpenAPI généré"""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema
        assert "/products" in schema["paths"]
    
    def test_swagger_ui_available(self, client):
        """✅ Test: Swagger UI disponible"""
        response = client.get("/docs")
        
        assert response.status_code == 200
        assert "swagger" in response.text.lower()


# ============ TEST D'INTÉGRATION ============

class TestIntegration:
    """Workflow complet"""
    
    def test_complete_workflow(self, client):
        """✅ Test: Workflow CRUD complet"""
        
        # 1. Créer 2 produits
        p1_response = client.post("/products", json={
            "name": "Laptop",
            "quantity": 10,
            "price": 1200.0
        })
        p1_id = p1_response.json()["id"]
        
        p2_response = client.post("/products", json={
            "name": "Mouse",
            "quantity": 50,
            "price": 25.0
        })
        p2_id = p2_response.json()["id"]
        
        # 2. Lister et vérifier
        list_response = client.get("/products")
        assert len(list_response.json()) == 2
        
        # 3. Modifier un produit
        update_response = client.put(f"/products/{p1_id}", json={"price": 1100.0})
        assert update_response.json()["price"] == 1100.0
        
        # 4. Supprimer un produit
        delete_response = client.delete(f"/products/{p2_id}")
        assert delete_response.status_code == 200
        
        # 5. Vérifier qu'il y a 1 produit
        final_list = client.get("/products")
        assert len(final_list.json()) == 1
        assert final_list.json()[0]["name"] == "Laptop"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])