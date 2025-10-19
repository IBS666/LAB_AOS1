# Dockerfile multi-stage pour optimiser la taille
FROM python:3.10-slim as base

# Variables d'environnement
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Répertoire de travail
WORKDIR /app

# Installer les dépendances système
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copier les fichiers de dépendances
COPY pyproject.toml ./

# Installer les dépendances Python
RUN pip install --no-cache-dir -e .

# Copier le code source
COPY monolithic ./monolithic
COPY soap ./soap
COPY rest ./rest

# Créer un utilisateur non-root pour la sécurité
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

USER appuser

# Exposer les ports
EXPOSE 8000

# Point d'entrée par défaut (REST API)
CMD ["uvicorn", "rest.main:app", "--host", "0.0.0.0", "--port", "8000"]