#!/bin/bash

# Script para iniciar el Sistema de Detección de Fraude
echo "🚀 Iniciando Sistema de Detección de Fraude..."

# Verificar que Docker esté ejecutándose
if ! docker info &> /dev/null; then
    echo "❌ Docker no está ejecutándose. Por favor inicia Docker primero."
    exit 1
fi

# Iniciar servicios
echo "🔧 Iniciando servicios..."
docker-compose up -d

# Esperar a que los servicios estén listos
echo "⏳ Esperando a que los servicios estén listos..."
sleep 20

# Verificar estado de los servicios
echo "🔍 Verificando estado de los servicios..."

# Redis
if docker-compose exec redis redis-cli ping | grep -q "PONG"; then
    echo "✅ Redis: Funcionando"
else
    echo "❌ Redis: No responde"
fi

# Backend
if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ Backend (Next.js): Funcionando"
else
    echo "❌ Backend (Next.js): No responde"
fi

# Streamlit Dashboard
if curl -s http://localhost:8501 > /dev/null; then
    echo "✅ Dashboard Streamlit: Funcionando"
else
    echo "❌ Dashboard Streamlit: No responde"
fi

# Airflow
if curl -s http://localhost:8080 > /dev/null; then
    echo "✅ Airflow: Funcionando"
else
    echo "❌ Airflow: No responde"
fi

echo ""
echo "🎉 Sistema iniciado!"
echo ""
echo "📋 URLs disponibles:"
echo "  🌐 Frontend: http://localhost:3000"
echo "  📊 Dashboard: http://localhost:8501"
echo "  🔄 Airflow: http://localhost:8080 (admin/admin)"
echo ""
echo "💡 Para ver logs en tiempo real: docker-compose logs -f"
echo "🛑 Para detener: docker-compose down"
