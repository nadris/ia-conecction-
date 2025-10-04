#!/bin/bash

# Script de configuración para el Sistema de Detección de Fraude
echo "🚀 Configurando Sistema de Detección de Fraude..."

# Verificar que Docker esté instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado. Por favor instala Docker primero."
    exit 1
fi

# Verificar que Docker Compose esté instalado
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose no está instalado. Por favor instala Docker Compose primero."
    exit 1
fi

echo "✅ Docker y Docker Compose están instalados"

# Crear directorios necesarios
echo "📁 Creando directorios..."
mkdir -p logs
mkdir -p data
mkdir -p models

# Construir imágenes de Docker
echo "🔨 Construyendo imágenes de Docker..."
docker-compose build

# Iniciar servicios
echo "🚀 Iniciando servicios..."
docker-compose up -d

# Esperar a que los servicios estén listos
echo "⏳ Esperando a que los servicios estén listos..."
sleep 30

# Verificar que Redis esté funcionando
echo "🔍 Verificando Redis..."
if docker-compose exec redis redis-cli ping | grep -q "PONG"; then
    echo "✅ Redis está funcionando"
else
    echo "❌ Redis no está respondiendo"
fi

# Entrenar modelo inicial
echo "🤖 Entrenando modelo inicial..."
docker-compose exec ai-model python train_model.py

echo "🎉 Configuración completada!"
echo ""
echo "📋 Servicios disponibles:"
echo "  - Frontend (Next.js): http://localhost:3000"
echo "  - Dashboard Streamlit: http://localhost:8501"
echo "  - Airflow: http://localhost:8080 (admin/admin)"
echo "  - Redis: localhost:6379"
echo ""
echo "🔧 Para detener los servicios: docker-compose down"
echo "📊 Para ver logs: docker-compose logs -f"
