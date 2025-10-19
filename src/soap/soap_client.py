
import requests
from lxml import etree


class SOAPClient:
    """Client simple pour appeler le service SOAP"""
    
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.namespace = {
            'soap': 'http://schemas.xmlsoap.org/soap/envelope/',
            'spy': 'product.service'
        }
    
    def _create_envelope(self, method_name, *params):
       
        envelope = etree.Element(
            '{http://schemas.xmlsoap.org/soap/envelope/}Envelope',
            nsmap={
                'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                'spy': 'product.service'
            }
        )
        
        body = etree.SubElement(envelope, '{http://schemas.xmlsoap.org/soap/envelope/}Body')
        method = etree.SubElement(body, f'{{product.service}}{method_name}')
        
        for tag, value in params:
            elem = etree.SubElement(method, f'{{product.service}}{tag}')
            elem.text = str(value)
        
        return etree.tostring(envelope, pretty_print=True, xml_declaration=True, encoding='UTF-8')
    
    def _send_request(self, envelope):
    
        headers = {'Content-Type': 'text/xml; charset=utf-8'}
        
        response = requests.post(self.base_url, data=envelope, headers=headers)
        response.raise_for_status()
        
        return etree.fromstring(response.content)
    
    def create_product(self, name, quantity, price):
       
        envelope = self._create_envelope(
            'CreateProduct',
            ('name', name),
            ('quantity', quantity),
            ('price', price)
        )
        
        response = self._send_request(envelope)
        
        # Parser la réponse
        product = response.find('.//spy:CreateProductResult', namespaces=self.namespace)
        
        if product is not None:
            return {
                'id': int(product.find('spy:id', namespaces=self.namespace).text),
                'name': product.find('spy:name', namespaces=self.namespace).text,
                'quantity': int(product.find('spy:quantity', namespaces=self.namespace).text),
                'price': float(product.find('spy:price', namespaces=self.namespace).text)
            }
        
        return None
    
    def get_product(self, product_id):
        
        envelope = self._create_envelope('GetProduct', ('product_id', product_id))
        
        response = self._send_request(envelope)
        
        product = response.find('.//spy:GetProductResult', namespaces=self.namespace)
        
        if product is not None:
            return {
                'id': int(product.find('spy:id', namespaces=self.namespace).text),
                'name': product.find('spy:name', namespaces=self.namespace).text,
                'quantity': int(product.find('spy:quantity', namespaces=self.namespace).text),
                'price': float(product.find('spy:price', namespaces=self.namespace).text)
            }
        
        return None
    
    def get_all_products(self):
        
        envelope = self._create_envelope('GetAllProducts')
        
        response = self._send_request(envelope)
        
        products = response.findall('.//spy:ProductSOAP', namespaces=self.namespace)
        
        result = []
        for product in products:
            result.append({
                'id': int(product.find('spy:id', namespaces=self.namespace).text),
                'name': product.find('spy:name', namespaces=self.namespace).text,
                'quantity': int(product.find('spy:quantity', namespaces=self.namespace).text),
                'price': float(product.find('spy:price', namespaces=self.namespace).text)
            })
        
        return result
    
    def update_product(self, product_id, name, quantity, price):
        """Appelle UpdateProduct"""
        envelope = self._create_envelope(
            'UpdateProduct',
            ('product_id', product_id),
            ('name', name),
            ('quantity', quantity),
            ('price', price)
        )
        
        response = self._send_request(envelope)
        
        product = response.find('.//spy:UpdateProductResult', namespaces=self.namespace)
        
        if product is not None:
            return {
                'id': int(product.find('spy:id', namespaces=self.namespace).text),
                'name': product.find('spy:name', namespaces=self.namespace).text,
                'quantity': int(product.find('spy:quantity', namespaces=self.namespace).text),
                'price': float(product.find('spy:price', namespaces=self.namespace).text)
            }
        
        return None
    
    def delete_product(self, product_id):
        
        envelope = self._create_envelope('DeleteProduct', ('product_id', product_id))
        
        response = self._send_request(envelope)
        
        result = response.find('.//spy:DeleteProductResult', namespaces=self.namespace)
        
        if result is not None:
            return result.text
        
        return None


# Script de test
if __name__ == "__main__":
    client = SOAPClient()
    
    print("=== Test SOAP Client ===\n")
    
    # 1. Créer un produit
    print("1. Création d'un produit...")
    product = client.create_product("Laptop Dell", 10, 1200.0)
    print(f"   Créé: {product}\n")
    
    # 2. Récupérer le produit
    print(f"2. Récupération du produit ID={product['id']}...")
    retrieved = client.get_product(product['id'])
    print(f"   Récupéré: {retrieved}\n")
    
    # 3. Modifier le produit
    print("3. Modification du produit...")
    updated = client.update_product(product['id'], "Laptop Dell XPS", 15, 1500.0)
    print(f"   Modifié: {updated}\n")
    
    # 4. Lister tous les produits
    print("4. Liste de tous les produits...")
    all_products = client.get_all_products()
    for p in all_products:
        print(f"   - {p}\n")
    
    # 5. Supprimer le produit
    print(f"5. Suppression du produit ID={product['id']}...")
    message = client.delete_product(product['id'])
    print(f"   Message: {message}\n")
    
    print("=== Tests terminés ===")