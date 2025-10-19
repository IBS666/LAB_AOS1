
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLineEdit, 
    QLabel, QMessageBox, QHeaderView, QDoubleSpinBox, QSpinBox
)
from PyQt5.QtCore import Qt
from .database import SessionLocal, init_db
from .crud import ProductCRUD


class ProductManagementGUI(QMainWindow):
    
    
    def __init__(self):
        super().__init__()
        self.db = SessionLocal()
        self.crud = ProductCRUD()
        self.init_ui()
        self.load_products()
    
    def init_ui(self):
       
        self.setWindowTitle("Gestion d'Inventaire - Version Monolithique")
        self.setGeometry(100, 100, 800, 600)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # --- Section de formulaire ---
        form_layout = QHBoxLayout()
        
        # Champs de saisie
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nom du produit")
        
        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(0)
        self.quantity_input.setMaximum(999999)
        self.quantity_input.setValue(0)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMinimum(0.0)
        self.price_input.setMaximum(999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setValue(0.0)
        
        form_layout.addWidget(QLabel("Nom:"))
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(QLabel("Quantité:"))
        form_layout.addWidget(self.quantity_input)
        form_layout.addWidget(QLabel("Prix:"))
        form_layout.addWidget(self.price_input)
        
        main_layout.addLayout(form_layout)
        
        # --- Boutons d'action ---
        button_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("Ajouter")
        self.add_btn.clicked.connect(self.add_product)
        
        self.update_btn = QPushButton("Modifier")
        self.update_btn.clicked.connect(self.update_product)
        
        self.delete_btn = QPushButton("Supprimer")
        self.delete_btn.clicked.connect(self.delete_product)
        
        self.refresh_btn = QPushButton("Actualiser")
        self.refresh_btn.clicked.connect(self.load_products)
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.update_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.refresh_btn)
        
        main_layout.addLayout(button_layout)
        
        # --- Tableau des produits ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Nom", "Quantité", "Prix"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        
        main_layout.addWidget(self.table)
        
        # Variable pour stocker l'ID sélectionné
        self.selected_id = None
    
    def load_products(self):

        try:
            products = self.crud.get_all_products(self.db)
            
            self.table.setRowCount(len(products))
            
            for row, product in enumerate(products):
                self.table.setItem(row, 0, QTableWidgetItem(str(product.id)))
                self.table.setItem(row, 1, QTableWidgetItem(product.name))
                self.table.setItem(row, 2, QTableWidgetItem(str(product.quantity)))
                self.table.setItem(row, 3, QTableWidgetItem(f"{product.price:.2f}"))
                
                # ID non éditable
                self.table.item(row, 0).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible de charger les produits: {str(e)}")
    
    def on_row_selected(self):
        """Gère la sélection d'une ligne"""
        selected_rows = self.table.selectedItems()
        
        if selected_rows:
            row = selected_rows[0].row()
            self.selected_id = int(self.table.item(row, 0).text())
            
            # Remplir le formulaire avec les données sélectionnées
            self.name_input.setText(self.table.item(row, 1).text())
            self.quantity_input.setValue(int(self.table.item(row, 2).text()))
            self.price_input.setValue(float(self.table.item(row, 3).text()))
    
    def add_product(self):
        """Ajoute un nouveau produit"""
        name = self.name_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Validation", "Le nom du produit est obligatoire")
            return
        
        try:
            quantity = self.quantity_input.value()
            price = self.price_input.value()
            
            self.crud.create_product(self.db, name, quantity, price)
            
            QMessageBox.information(self, "Succès", "Produit ajouté avec succès")
            self.clear_form()
            self.load_products()
        
        except ValueError as e:
            QMessageBox.warning(self, "Validation", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'ajout: {str(e)}")
    
    def update_product(self):
        """Met à jour le produit sélectionné"""
        if not self.selected_id:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner un produit")
            return
        
        name = self.name_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Validation", "Le nom du produit est obligatoire")
            return
        
        try:
            quantity = self.quantity_input.value()
            price = self.price_input.value()
            
            product = self.crud.update_product(
                self.db, self.selected_id, name, quantity, price
            )
            
            if product:
                QMessageBox.information(self, "Succès", "Produit modifié avec succès")
                self.clear_form()
                self.load_products()
            else:
                QMessageBox.warning(self, "Erreur", "Produit introuvable")
        
        except ValueError as e:
            QMessageBox.warning(self, "Validation", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la modification: {str(e)}")
    
    def delete_product(self):
        """Supprime le produit sélectionné"""
        if not self.selected_id:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner un produit")
            return
        
        reply = QMessageBox.question(
            self, "Confirmation", 
            "Êtes-vous sûr de vouloir supprimer ce produit ?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                success = self.crud.delete_product(self.db, self.selected_id)
                
                if success:
                    QMessageBox.information(self, "Succès", "Produit supprimé")
                    self.clear_form()
                    self.load_products()
                else:
                    QMessageBox.warning(self, "Erreur", "Produit introuvable")
            
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression: {str(e)}")
    
    def clear_form(self):
        """Réinitialise le formulaire"""
        self.name_input.clear()
        self.quantity_input.setValue(0)
        self.price_input.setValue(0.0)
        self.selected_id = None
        self.table.clearSelection()
    
    def closeEvent(self, event):
        """Ferme proprement la connexion DB à la fermeture"""
        self.db.close()
        event.accept()


def main():
    """Point d'entrée de l'application"""
    # Initialiser la base de données
    init_db()
    
    # Lancer l'application
    app = QApplication(sys.argv)
    window = ProductManagementGUI()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()