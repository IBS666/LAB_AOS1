
from spyne import Application, ServiceBase, rpc, Integer32, Unicode, Double, Array, Fault
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from sqlalchemy.orm import Session

from .database import SessionLocal, init_db
from .models import ProductSOAP, ProductDB


class ProductService(ServiceBase):
    """
    Service SOAP exposant les opérations CRUD
    Chaque méthode @rpc devient un endpoint SOAP
    """
    
    @rpc(Unicode, Integer32, Double, _returns=ProductSOAP)
    def CreateProduct(ctx, name, quantity, price):
        
        # Validation
        if not name or name.strip() == "":
            raise Fault("Client.ValidationError", "Le nom est obligatoire")
        
        if quantity < 0:
            raise Fault("Client.ValidationError", "La quantité ne peut pas être négative")
        
        if price < 0:
            raise Fault("Client.ValidationError", "Le prix ne peut pas être négatif")
        
        # Création dans la DB
        db: Session = SessionLocal()
        try:
            product = ProductDB(
                name=name.strip(),
                quantity=quantity,
                price=price
            )
            
            db.add(product)
            db.commit()
            db.refresh(product)
            
            return ProductSOAP.from_db(product)
        
        except Exception as e:
            db.rollback()
            raise Fault("Server.DatabaseError", f"Erreur DB: {str(e)}")
        
        finally:
            db.close()
    
    @rpc(Integer32, _returns=ProductSOAP)
    def GetProduct(ctx, product_id):
        
        db: Session = SessionLocal()
        try:
            product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
            
            if not product:
                raise Fault("Client.NotFound", f"Produit {product_id} introuvable")
            
            return ProductSOAP.from_db(product)
        
        finally:
            db.close()
    
    @rpc(_returns=Array(ProductSOAP))
    def GetAllProducts(ctx):
        
        db: Session = SessionLocal()
        try:
            products = db.query(ProductDB).all()
            return [ProductSOAP.from_db(p) for p in products]
        
        finally:
            db.close()
    
    @rpc(Integer32, Unicode, Integer32, Double, _returns=ProductSOAP)
    def UpdateProduct(ctx, product_id, name, quantity, price):
        
        # Validation
        if quantity < 0:
            raise Fault("Client.ValidationError", "La quantité ne peut pas être négative")
        
        if price < 0:
            raise Fault("Client.ValidationError", "Le prix ne peut pas être négatif")
        
        db: Session = SessionLocal()
        try:
            product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
            
            if not product:
                raise Fault("Client.NotFound", f"Produit {product_id} introuvable")
            
            # Mise à jour
            if name and name.strip():
                product.name = name.strip()
            product.quantity = quantity
            product.price = price
            
            db.commit()
            db.refresh(product)
            
            return ProductSOAP.from_db(product)
        
        except Fault:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise Fault("Server.DatabaseError", f"Erreur DB: {str(e)}")
        
        finally:
            db.close()
    
    @rpc(Integer32, _returns=Unicode)
    def DeleteProduct(ctx, product_id):
        
        db: Session = SessionLocal()
        try:
            product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
            
            if not product:
                raise Fault("Client.NotFound", f"Produit {product_id} introuvable")
            
            db.delete(product)
            db.commit()
            
            return f"Produit {product_id} supprimé avec succès"
        
        except Fault:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise Fault("Server.DatabaseError", f"Erreur DB: {str(e)}")
        
        finally:
            db.close()


# Création de l'application SOAP
def create_soap_app():
    
    
    # Initialiser la DB
    init_db()
    
    # Configuration Spyne
    application = Application(
        [ProductService],  # Services à exposer
        tns='product.service',  # Target namespace
        in_protocol=Soap11(validator='lxml'),  # SOAP 1.1 avec validation XML
        out_protocol=Soap11()
    )
    
    # Wrapper WSGI
    wsgi_app = WsgiApplication(application)
    
    return wsgi_app


# Point d'entrée pour serveur WSGI (ex: gunicorn)
application = create_soap_app()


if __name__ == "__main__":
    """Lancement en mode dev"""
    from wsgiref.simple_server import make_server
    
    print("🚀 Service SOAP démarré sur http://localhost:8000")
    print("📄 WSDL disponible sur http://localhost:8000/?wsdl")
    
    server = make_server('0.0.0.0', 8000, application)
    server.serve_forever()