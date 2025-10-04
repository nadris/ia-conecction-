import pandas as pd
import numpy as np
from sklearn.datasets import make_classification
import random
from datetime import datetime, timedelta

def generate_synthetic_fraud_data(n_samples=10000, fraud_ratio=0.1):
    """
    Genera datos sintéticos para entrenar el modelo de detección de fraude
    """
    np.random.seed(42)
    random.seed(42)
    
    # Generar características básicas
    n_fraud = int(n_samples * fraud_ratio)
    n_normal = n_samples - n_fraud
    
    # Datos normales
    normal_data = []
    for _ in range(n_normal):
        age = np.random.normal(35, 12)
        age = max(18, min(80, int(age)))
        
        income = np.random.lognormal(8, 0.5)  # Distribución log-normal para ingresos
        income = max(1000, income)
        
        # Montos normalmente más pequeños para transacciones legítimas
        amount = np.random.exponential(500)
        amount = min(amount, income * 0.3)  # No más del 30% de ingresos
        
        transaction_type = np.random.choice(['domestic', 'international', 'online', 'atm'], 
                                          p=[0.6, 0.1, 0.2, 0.1])
        
        location = np.random.choice(['low_risk_country', 'medium_risk_country', 'high_risk_country'],
                                 p=[0.7, 0.2, 0.1])
        
        # Horario más común durante el día
        hour = np.random.randint(0, 24)
        
        normal_data.append({
            'age': age,
            'income': income,
            'amount': amount,
            'transaction_type': transaction_type,
            'location': location,
            'hour': hour,
            'is_fraud': 0
        })
    
    # Datos de fraude
    fraud_data = []
    for _ in range(n_fraud):
        age = np.random.normal(30, 10)
        age = max(18, min(80, int(age)))
        
        income = np.random.lognormal(7.5, 0.6)
        income = max(1000, income)
        
        # Montos más altos para transacciones fraudulentas
        amount = np.random.exponential(2000)
        amount = min(amount, income * 2)  # Puede exceder ingresos
        
        # Más probabilidad de transacciones internacionales y en línea
        transaction_type = np.random.choice(['domestic', 'international', 'online', 'atm'], 
                                          p=[0.2, 0.3, 0.4, 0.1])
        
        # Más probabilidad de países de alto riesgo
        location = np.random.choice(['low_risk_country', 'medium_risk_country', 'high_risk_country'],
                                 p=[0.2, 0.3, 0.5])
        
        # Más actividad en horarios nocturnos
        hour = np.random.randint(0, 24)
        
        fraud_data.append({
            'age': age,
            'income': income,
            'amount': amount,
            'transaction_type': transaction_type,
            'location': location,
            'hour': hour,
            'is_fraud': 1
        })
    
    # Combinar datos
    all_data = normal_data + fraud_data
    random.shuffle(all_data)
    
    # Crear DataFrame
    df = pd.DataFrame(all_data)
    
    # Agregar características derivadas
    df['income_ratio'] = df['amount'] / df['income']
    df['age_group'] = pd.cut(df['age'], bins=[0, 25, 35, 50, 100], labels=['young', 'adult', 'middle', 'senior'])
    df['amount_category'] = pd.cut(df['amount'], bins=[0, 100, 500, 1000, 5000, float('inf')], 
                                 labels=['low', 'medium', 'high', 'very_high', 'extreme'])
    
    # Codificar variables categóricas
    df = pd.get_dummies(df, columns=['transaction_type', 'location', 'age_group', 'amount_category'])
    
    return df

def save_data_to_csv(df, filename='fraud_data.csv'):
    """Guarda los datos en un archivo CSV"""
    df.to_csv(filename, index=False)
    print(f"Datos guardados en {filename}")
    print(f"Forma de los datos: {df.shape}")
    print(f"Distribución de fraude: {df['is_fraud'].value_counts()}")

if __name__ == "__main__":
    # Generar datos sintéticos
    print("Generando datos sintéticos para detección de fraude...")
    fraud_data = generate_synthetic_fraud_data(n_samples=10000, fraud_ratio=0.15)
    
    # Guardar datos
    save_data_to_csv(fraud_data, 'fraud_data.csv')
    
    # Mostrar estadísticas
    print("\nEstadísticas de los datos generados:")
    print(fraud_data.describe())
    
    print("\nDistribución por tipo de transacción:")
    print(fraud_data.groupby('is_fraud').agg({
        'amount': ['mean', 'std'],
        'income': ['mean', 'std'],
        'age': ['mean', 'std']
    }))
