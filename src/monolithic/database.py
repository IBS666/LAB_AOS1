"""
Configuration de la base de données PostgreSQL avec SQLAlchemy 2.0
Fichier: part1_monolithic/database.py (ou part2_soap/database.py, part3_rest/database.py)
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# URL de connexion PostgreSQL
DATABASE_URL = "postgresql://postgres:Ismail-sql21@localhost:5432/tpDB"

# Création du moteur SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Active les logs SQL (utile pour débugger)
    pool_pre_ping=True  # Vérifie la connexion avant utilisation
)

# Classe de base pour tous les modèles (SQLAlchemy 2.0)
Base = declarative_base()

# Factory de sessions pour les transactions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    Générateur de session de base de données
    Utilisation: with get_db() as db: ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialise la base de données (crée les tables)
    """
    Base.metadata.create_all(bind=engine)