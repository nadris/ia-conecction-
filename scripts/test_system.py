#!/usr/bin/env python3
"""
Script de prueba para el Sistema de Detección de Fraude
"""

import requests
import json
import time
import random
from datetime import datetime

# Configuración
BACKEND_URL = "http://localhost:3000"
STREAMLIT_URL = "http://localhost:8501"
AIRFLOW_URL = "http://localhost:8080"

def test_backend_api():
    """Probar la API del backend"""
    print("🧪 Probando API del backend...")
    
    # Datos de prueba
    test_transactions = [
        {
            "name": "Juan Pérez",
            "age": 35,
            "gender": "male",
            "amount": 1500.00,
            "income": 5000.00,
            "transactionType": "domestic",
            "location": "low_risk_country"
        },
        {
            "name": "María García",
            "age": 25,
            "gender": "female",
            "amount": 8000.00,
            "income": 3000.00,
            "transactionType": "international",
            "location": "high_risk_country"
        },
        {
            "name": "Carlos López",
            "age": 45,
            "gender": "male",
            "amount": 500.00,
            "income": 4000.00,
            "transactionType": "online",
            "location": "medium_risk_country"
        }
    ]
    
    try:
        for i, transaction in enumerate(test_transactions):
            print(f"  📝 Enviando transacción {i+1}...")
            
            response = requests.post(
                f"{BACKEND_URL}/api/transactions",
                json=transaction,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"    ✅ Transacción procesada: {result['prediction']['isFraud']}")
                print(f"    📊 Confianza: {result['prediction']['confidence']:.2f}")
            else:
                print(f"    ❌ Error: {response.status_code} - {response.text}")
            
            time.sleep(1)
        
        # Probar endpoint de estadísticas
        print("  📊 Probando estadísticas...")
        stats_response = requests.get(f"{BACKEND_URL}/api/statistics", timeout=10)
        
        if stats_response.status_code == 200:
            stats = stats_response.json()
            print(f"    ✅ Estadísticas obtenidas: {stats['statistics']['totalTransactions']} transacciones")
        else:
            print(f"    ❌ Error obteniendo estadísticas: {stats_response.status_code}")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"    ❌ Error de conexión: {e}")
        return False

def test_streamlit_dashboard():
    """Probar el dashboard de Streamlit"""
    print("🧪 Probando dashboard de Streamlit...")
    
    try:
        response = requests.get(STREAMLIT_URL, timeout=10)
        
        if response.status_code == 200:
            print("  ✅ Dashboard accesible")
            return True
        else:
            print(f"  ❌ Error: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Error de conexión: {e}")
        return False

def test_airflow():
    """Probar Airflow"""
    print("🧪 Probando Airflow...")
    
    try:
        response = requests.get(AIRFLOW_URL, timeout=10)
        
        if response.status_code == 200:
            print("  ✅ Airflow accesible")
            return True
        else:
            print(f"  ❌ Error: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Error de conexión: {e}")
        return False

def generate_test_data():
    """Generar datos de prueba adicionales"""
    print("📊 Generando datos de prueba adicionales...")
    
    # Generar transacciones aleatorias
    for i in range(10):
        transaction = {
            "name": f"Usuario Test {i+1}",
            "age": random.randint(18, 65),
            "gender": random.choice(["male", "female", "other"]),
            "amount": round(random.uniform(100, 5000), 2),
            "income": round(random.uniform(2000, 8000), 2),
            "transactionType": random.choice(["domestic", "international", "online", "atm"]),
            "location": random.choice(["low_risk_country", "medium_risk_country", "high_risk_country"])
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/transactions",
                json=transaction,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            if response.status_code == 200:
                print(f"  ✅ Transacción {i+1} generada")
            else:
                print(f"  ❌ Error en transacción {i+1}")
                
        except requests.exceptions.RequestException as e:
            print(f"  ❌ Error generando transacción {i+1}: {e}")
        
        time.sleep(0.5)

def main():
    """Función principal de prueba"""
    print("🚀 Iniciando pruebas del Sistema de Detección de Fraude")
    print("=" * 60)
    
    # Esperar un poco para que los servicios estén listos
    print("⏳ Esperando que los servicios estén listos...")
    time.sleep(10)
    
    # Ejecutar pruebas
    tests = [
        ("Backend API", test_backend_api),
        ("Streamlit Dashboard", test_streamlit_dashboard),
        ("Airflow", test_airflow)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n🔍 Ejecutando: {test_name}")
        results[test_name] = test_func()
    
    # Generar datos de prueba
    print(f"\n📊 Generando datos de prueba...")
    generate_test_data()
    
    # Resumen de resultados
    print("\n" + "=" * 60)
    print("📋 RESUMEN DE PRUEBAS")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASÓ" if result else "❌ FALLÓ"
        print(f"  {test_name}: {status}")
    
    print(f"\n🎯 Resultado: {passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("🎉 ¡Todas las pruebas pasaron! El sistema está funcionando correctamente.")
    else:
        print("⚠️  Algunas pruebas fallaron. Revisa los logs para más detalles.")
    
    print("\n📋 URLs del sistema:")
    print(f"  🌐 Frontend: {BACKEND_URL}")
    print(f"  📊 Dashboard: {STREAMLIT_URL}")
    print(f"  🔄 Airflow: {AIRFLOW_URL}")

if __name__ == "__main__":
    main()
