from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
import redis
import json
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, accuracy_score
from sklearn.preprocessing import StandardScaler
import joblib
import io
import base64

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
    'retry_delay': timedelta(minutes=2),
}

# Definir el DAG
dag = DAG(
    'frequent_model_retraining',
    default_args=default_args,
    description='Reentrenamiento frecuente del modelo cada 10 minutos',
    schedule_interval=timedelta(minutes=10),  # Cada 10 minutos
    catchup=False,
    max_active_runs=1,  # Solo una ejecución a la vez
    tags=['fraud', 'ml', 'redis', 'frequent'],
)

def get_redis_connection():
    """Obtener conexión a Redis"""
    return redis.from_url(REDIS_URL)

def collect_recent_transactions():
    """Recolectar transacciones recientes desde Redis"""
    try:
        r = get_redis_connection()
        
        # Obtener todas las transacciones
        transactions = r.lrange('transactions', 0, -1)
        
        if not transactions:
            print("No hay transacciones en Redis")
            return []
        
        # Convertir de JSON
        transaction_data = []
        for tx in transactions:
            try:
                tx_data = json.loads(tx)
                # Asegurar que tiene los campos necesarios
                if all(key in tx_data for key in ['amount', 'age', 'income', 'transactionType', 'location', 'gender']):
                    transaction_data.append(tx_data)
            except (json.JSONDecodeError, KeyError):
                continue
        
        print(f"Recolectadas {len(transaction_data)} transacciones válidas")
        return transaction_data
        
    except Exception as e:
        print(f"Error recolectando transacciones: {e}")
        raise e

def generate_synthetic_data():
    """Generar datos sintéticos para aumentar el dataset"""
    try:
        np.random.seed(42)
        
        synthetic_data = []
        for _ in range(200):  # Generar 200 transacciones sintéticas
            age = np.random.normal(35, 12)
            age = max(18, min(80, int(age)))
            
            income = np.random.lognormal(8, 0.5)
            income = max(1000, income)
            
            amount = np.random.exponential(500)
            amount = min(amount, income * 0.8)
            
            gender = np.random.choice(['male', 'female', 'other'])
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
            elif age < 20 and amount > income * 0.5:
                is_fraud = 1
            
            synthetic_data.append({
                'age': age,
                'income': income,
                'amount': amount,
                'gender': gender,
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
        real_data = context['task_instance'].xcom_pull(task_ids='collect_recent_transactions')
        
        # Obtener datos sintéticos
        synthetic_data = context['task_instance'].xcom_pull(task_ids='generate_synthetic_data')
        
        # Combinar datos
        all_data = real_data + synthetic_data
        
        if len(all_data) < 50:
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
        df = pd.get_dummies(df, columns=['transactionType', 'location', 'age_group', 'amount_category', 'gender'])
        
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

def train_and_save_model(**context):
    """Entrenar modelo y guardarlo en Redis con nombre de fecha/hora"""
    try:
        training_data = context['task_instance'].xcom_pull(task_ids='prepare_training_data')
        
        if not training_data:
            print("No hay datos para entrenar")
            return None
        
        # Convertir datos de vuelta a DataFrame
        X = pd.DataFrame(training_data['X'])
        y = pd.Series(training_data['y'])
        
        # Dividir datos
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Escalar características
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Entrenar modelo
        model = RandomForestClassifier(
            n_estimators=50,  # Menos árboles para entrenamiento más rápido
            max_depth=8,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1
        )
        
        model.fit(X_train_scaled, y_train)
        
        # Evaluar modelo
        y_pred = model.predict(X_test_scaled)
        y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        
        print(f"Modelo entrenado - Accuracy: {accuracy:.4f}, ROC AUC: {roc_auc:.4f}")
        
        # Crear nombre con fecha y hora
        now = datetime.now()
        model_name = f"fraud_model_{now.strftime('%Y%m%d_%H%M%S')}"
        
        # Guardar modelo en Redis con nombre de fecha/hora
        r = get_redis_connection()
        
        # Serializar modelo usando base64
        model_buffer = io.BytesIO()
        joblib.dump(model, model_buffer)
        model_bytes = model_buffer.getvalue()
        model_base64 = base64.b64encode(model_bytes).decode('utf-8')
        
        scaler_buffer = io.BytesIO()
        joblib.dump(scaler, scaler_buffer)
        scaler_bytes = scaler_buffer.getvalue()
        scaler_base64 = base64.b64encode(scaler_bytes).decode('utf-8')
        
        model_data = {
            'model': model_base64,
            'scaler': scaler_base64,
            'feature_columns': training_data['feature_columns'],
            'metrics': {
                'accuracy': accuracy,
                'roc_auc': roc_auc,
                'training_date': now.isoformat(),
                'data_size': training_data['data_size']
            },
            'version': 'frequent_retrain',
            'created_at': now.isoformat()
        }
        
        # Guardar con nombre de fecha/hora
        r.set(model_name, json.dumps(model_data, default=str))
        
        # También actualizar el modelo principal
        r.set('fraud_detection_model', json.dumps(model_data, default=str))
        
        print(f"Modelo guardado como '{model_name}' y actualizado en Redis")
        
        # Limpiar modelos antiguos (mantener solo los últimos 10)
        cleanup_old_models()
        
        return {
            'model_name': model_name,
            'accuracy': accuracy,
            'roc_auc': roc_auc,
            'data_size': training_data['data_size']
        }
        
    except Exception as e:
        print(f"Error entrenando modelo: {e}")
        raise e

def cleanup_old_models():
    """Limpiar modelos antiguos, mantener solo los últimos 10"""
    try:
        r = get_redis_connection()
        
        # Obtener todas las claves que empiecen con 'fraud_model_'
        keys = r.keys('fraud_model_*')
        
        if len(keys) > 10:
            # Ordenar por timestamp (asumiendo formato YYYYMMDD_HHMMSS)
            keys_sorted = sorted(keys, reverse=True)
            
            # Eliminar los más antiguos
            keys_to_delete = keys_sorted[10:]
            for key in keys_to_delete:
                r.delete(key)
                print(f"Modelo antiguo eliminado: {key.decode()}")
        
        print(f"Limpieza completada. Modelos restantes: {len(keys)}")
        
    except Exception as e:
        print(f"Error limpiando modelos antiguos: {e}")

def validate_model_quality(**context):
    """Validar calidad del modelo entrenado"""
    try:
        training_results = context['task_instance'].xcom_pull(task_ids='train_and_save_model')
        
        if not training_results:
            print("No hay resultados de entrenamiento para validar")
            return False
        
        # Validar métricas
        accuracy = training_results['accuracy']
        roc_auc = training_results['roc_auc']
        
        # Criterios de validación más flexibles para entrenamiento frecuente
        if accuracy < 0.6:
            print(f"Accuracy demasiado baja: {accuracy}")
            return False
        
        if roc_auc < 0.5:
            print(f"ROC AUC demasiado bajo: {roc_auc}")
            return False
        
        print(f"Modelo validado exitosamente - Accuracy: {accuracy:.4f}, ROC AUC: {roc_auc:.4f}")
        return True
        
    except Exception as e:
        print(f"Error validando modelo: {e}")
        return False

# Definir tareas
collect_data_task = PythonOperator(
    task_id='collect_recent_transactions',
    python_callable=collect_recent_transactions,
    dag=dag,
)

generate_data_task = PythonOperator(
    task_id='generate_synthetic_data',
    python_callable=generate_synthetic_data,
    dag=dag,
)

prepare_data_task = PythonOperator(
    task_id='prepare_training_data',
    python_callable=prepare_training_data,
    dag=dag,
)

train_model_task = PythonOperator(
    task_id='train_and_save_model',
    python_callable=train_and_save_model,
    dag=dag,
)

validate_model_task = PythonOperator(
    task_id='validate_model_quality',
    python_callable=validate_model_quality,
    dag=dag,
)

# Definir dependencias
[collect_data_task, generate_data_task] >> prepare_data_task
prepare_data_task >> train_model_task
train_model_task >> validate_model_task
