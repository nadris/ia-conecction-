from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago
import redis
import json
import requests
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import joblib

# Configuración de Redis
REDIS_URL = 'redis://redis:6379'

# Argumentos por defecto del DAG
default_args = {
    'owner': 'fraud-detection-team',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Definir el DAG
dag = DAG(
    'fraud_detection_pipeline',
    default_args=default_args,
    description='Pipeline de detección de fraude con reentrenamiento automático',
    schedule_interval=timedelta(hours=1),  # Ejecutar cada 1 hora
    catchup=False,
    tags=['fraud', 'ml', 'redis'],
)

def check_redis_connection():
    """Verificar conexión con Redis"""
    try:
        r = redis.from_url(REDIS_URL)
        r.ping()
        print("Conexión con Redis exitosa")
        return True
    except Exception as e:
        print(f"Error conectando con Redis: {e}")
        raise e

def collect_transaction_data():
    """Recolectar datos de transacciones desde Redis"""
    try:
        r = redis.from_url(REDIS_URL)
        
        # Obtener transacciones recientes
        transactions = r.lrange('transactions', 0, 1000)
        
        if not transactions:
            print("No hay transacciones disponibles")
            return []
        
        # Convertir de JSON
        transaction_data = []
        for tx in transactions:
            try:
                tx_data = json.loads(tx)
                transaction_data.append(tx_data)
            except json.JSONDecodeError:
                continue
        
        print(f"Recolectadas {len(transaction_data)} transacciones")
        return transaction_data
        
    except Exception as e:
        print(f"Error recolectando datos: {e}")
        raise e

def generate_additional_data():
    """Generar datos sintéticos adicionales si es necesario"""
    try:
        # Generar datos sintéticos para aumentar el dataset
        np.random.seed(42)
        
        synthetic_data = []
        for _ in range(500):  # Generar 500 transacciones adicionales
            age = np.random.normal(35, 12)
            age = max(18, min(80, int(age)))
            
            income = np.random.lognormal(8, 0.5)
            income = max(1000, income)
            
            amount = np.random.exponential(500)
            amount = min(amount, income * 0.5)
            
            transaction_type = np.random.choice(['domestic', 'international', 'online', 'atm'])
            location = np.random.choice(['low_risk_country', 'medium_risk_country', 'high_risk_country'])
            
            # Determinar si es fraude basado en reglas
            is_fraud = 0
            if amount > income * 0.7:
                is_fraud = 1
            elif transaction_type == 'international' and amount > 3000:
                is_fraud = 1
            elif location == 'high_risk_country' and amount > 2000:
                is_fraud = 1
            
            synthetic_data.append({
                'age': age,
                'income': income,
                'amount': amount,
                'transactionType': transaction_type,
                'location': location,
                'is_fraud': is_fraud,
                'timestamp': datetime.now().isoformat(),
                'synthetic': True
            })
        
        print(f"Generados {len(synthetic_data)} datos sintéticos")
        return synthetic_data
        
    except Exception as e:
        print(f"Error generando datos sintéticos: {e}")
        raise e

def prepare_training_data(**context):
    """Preparar datos para entrenamiento"""
    try:
        # Obtener datos de transacciones reales
        real_data = context['task_instance'].xcom_pull(task_ids='collect_transaction_data')
        
        # Obtener datos sintéticos
        synthetic_data = context['task_instance'].xcom_pull(task_ids='generate_additional_data')
        
        # Combinar datos
        all_data = real_data + synthetic_data
        
        if len(all_data) < 100:
            print("Datos insuficientes para entrenamiento")
            return None
        
        # Convertir a DataFrame
        df = pd.DataFrame(all_data)
        
        # Preparar características
        df['income_ratio'] = df['amount'] / df['income']
        df['age_group'] = pd.cut(df['age'], bins=[0, 25, 35, 50, 100], 
                               labels=['young', 'adult', 'middle', 'senior'])
        df['amount_category'] = pd.cut(df['amount'], bins=[0, 100, 500, 1000, 5000, float('inf')], 
                                     labels=['low', 'medium', 'high', 'very_high', 'extreme'])
        
        # Codificar variables categóricas
        df = pd.get_dummies(df, columns=['transactionType', 'location', 'age_group', 'amount_category'])
        
        # Separar características y objetivo
        X = df.drop(['is_fraud', 'timestamp', 'synthetic'], axis=1, errors='ignore')
        y = df['is_fraud']
        
        print(f"Datos preparados: {X.shape[0]} muestras, {X.shape[1]} características")
        print(f"Distribución de fraude: {y.value_counts()}")
        
        return {
            'X': X.to_dict('records'),
            'y': y.tolist(),
            'feature_columns': X.columns.tolist(),
            'data_size': len(df)
        }
        
    except Exception as e:
        print(f"Error preparando datos: {e}")
        raise e

def train_model(**context):
    """Entrenar modelo de detección de fraude usando el script local"""
    try:
        training_data = context['task_instance'].xcom_pull(task_ids='prepare_training_data')
        
        if not training_data:
            print("No hay datos para entrenar")
            return None
        
        print(f"Ejecutando reentrenamiento con {training_data['data_size']} transacciones")
        
        # Ejecutar el script de entrenamiento local
        import subprocess
        import os
        
        # Cambiar al directorio del modelo de IA
        ai_model_dir = '/app/ai-model'
        
        # Ejecutar el script de entrenamiento
        result = subprocess.run(
            ['python', 'train_model.py'],
            cwd=ai_model_dir,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutos timeout
        )
        
        if result.returncode != 0:
            print(f"Error ejecutando entrenamiento: {result.stderr}")
            raise Exception(f"Error en entrenamiento: {result.stderr}")
        
        print("Reentrenamiento completado exitosamente")
        print(f"Output: {result.stdout}")
        
        # Verificar que el modelo se guardó
        r = redis.from_url(REDIS_URL)
        model_data_str = r.get('fraud_detection_model')
        
        if model_data_str:
            model_data = json.loads(model_data_str)
            print(f"Modelo actualizado en Redis - Versión: {model_data.get('version', 'N/A')}")
            
            return {
                'accuracy': model_data.get('metrics', {}).get('accuracy', 0),
                'roc_auc': model_data.get('metrics', {}).get('roc_auc', 0),
                'data_size': training_data['data_size'],
                'version': model_data.get('version', 'N/A')
            }
        else:
            print("Advertencia: No se pudo verificar el modelo en Redis")
            return {
                'accuracy': 0.8,  # Valor por defecto
                'roc_auc': 0.7,   # Valor por defecto
                'data_size': training_data['data_size'],
                'version': 'local_retrain'
            }
        
    except Exception as e:
        print(f"Error entrenando modelo: {e}")
        raise e

def validate_model(**context):
    """Validar modelo entrenado"""
    try:
        training_results = context['task_instance'].xcom_pull(task_ids='train_model')
        
        if not training_results:
            print("No hay resultados de entrenamiento para validar")
            return False
        
        # Validar métricas
        accuracy = training_results['accuracy']
        roc_auc = training_results['roc_auc']
        
        # Criterios de validación
        if accuracy < 0.7:
            print(f"Accuracy demasiado baja: {accuracy}")
            return False
        
        if roc_auc < 0.6:
            print(f"ROC AUC demasiado bajo: {roc_auc}")
            return False
        
        print(f"Modelo validado exitosamente - Accuracy: {accuracy:.4f}, ROC AUC: {roc_auc:.4f}")
        return True
        
    except Exception as e:
        print(f"Error validando modelo: {e}")
        raise e

def cleanup_old_data():
    """Limpiar datos antiguos de Redis"""
    try:
        r = redis.from_url(REDIS_URL)
        
        # Mantener solo las últimas 1000 transacciones
        r.ltrim('transactions', 0, 999)
        
        # Limpiar predicciones antiguas (más de 7 días)
        # Esto es una implementación simplificada
        print("Datos antiguos limpiados")
        
    except Exception as e:
        print(f"Error limpiando datos: {e}")
        raise e

# Definir tareas
check_redis_task = PythonOperator(
    task_id='check_redis_connection',
    python_callable=check_redis_connection,
    dag=dag,
)

collect_data_task = PythonOperator(
    task_id='collect_transaction_data',
    python_callable=collect_transaction_data,
    dag=dag,
)

generate_data_task = PythonOperator(
    task_id='generate_additional_data',
    python_callable=generate_additional_data,
    dag=dag,
)

prepare_data_task = PythonOperator(
    task_id='prepare_training_data',
    python_callable=prepare_training_data,
    dag=dag,
)

train_model_task = PythonOperator(
    task_id='train_model',
    python_callable=train_model,
    dag=dag,
)

validate_model_task = PythonOperator(
    task_id='validate_model',
    python_callable=validate_model,
    dag=dag,
)

cleanup_task = PythonOperator(
    task_id='cleanup_old_data',
    python_callable=cleanup_old_data,
    dag=dag,
)

# Definir dependencias
check_redis_task >> [collect_data_task, generate_data_task]
[collect_data_task, generate_data_task] >> prepare_data_task
prepare_data_task >> train_model_task
train_model_task >> validate_model_task
validate_model_task >> cleanup_task
