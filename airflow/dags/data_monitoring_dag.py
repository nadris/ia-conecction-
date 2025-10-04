from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
import redis
import json
import pandas as pd
import numpy as np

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
    'data_monitoring_pipeline',
    default_args=default_args,
    description='Monitoreo de datos y estadísticas del sistema de detección de fraude',
    schedule_interval=timedelta(hours=1),  # Ejecutar cada hora
    catchup=False,
    tags=['monitoring', 'data', 'statistics'],
)

def collect_system_metrics():
    """Recolectar métricas del sistema"""
    try:
        r = redis.from_url(REDIS_URL)
        
        # Obtener transacciones recientes
        transactions = r.lrange('transactions', 0, 100)
        
        if not transactions:
            print("No hay transacciones para analizar")
            return {
                'total_transactions': 0,
                'fraud_rate': 0,
                'avg_amount': 0,
                'avg_confidence': 0
            }
        
        # Analizar transacciones
        transaction_data = []
        for tx in transactions:
            try:
                tx_data = json.loads(tx)
                transaction_data.append(tx_data)
            except json.JSONDecodeError:
                continue
        
        if not transaction_data:
            return {
                'total_transactions': 0,
                'fraud_rate': 0,
                'avg_amount': 0,
                'avg_confidence': 0
            }
        
        # Calcular métricas
        total_transactions = len(transaction_data)
        fraud_transactions = sum(1 for tx in transaction_data if tx.get('prediction', {}).get('isFraud', False))
        fraud_rate = (fraud_transactions / total_transactions) * 100 if total_transactions > 0 else 0
        
        avg_amount = np.mean([tx.get('amount', 0) for tx in transaction_data])
        avg_confidence = np.mean([tx.get('prediction', {}).get('confidence', 0) for tx in transaction_data])
        
        metrics = {
            'total_transactions': total_transactions,
            'fraud_transactions': fraud_transactions,
            'fraud_rate': round(fraud_rate, 2),
            'avg_amount': round(avg_amount, 2),
            'avg_confidence': round(avg_confidence, 2),
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"Métricas recolectadas: {metrics}")
        return metrics
        
    except Exception as e:
        print(f"Error recolectando métricas: {e}")
        raise e

def check_data_quality():
    """Verificar calidad de los datos"""
    try:
        r = redis.from_url(REDIS_URL)
        
        # Obtener transacciones recientes
        transactions = r.lrange('transactions', 0, 1000)
        
        if not transactions:
            print("No hay datos para verificar")
            return {
                'data_quality_score': 100,
                'issues': [],
                'total_records': 0
            }
        
        # Analizar calidad de datos
        issues = []
        valid_records = 0
        
        for tx in transactions:
            try:
                tx_data = json.loads(tx)
                
                # Verificar campos requeridos
                required_fields = ['name', 'age', 'amount', 'income', 'prediction']
                missing_fields = [field for field in required_fields if field not in tx_data]
                
                if missing_fields:
                    issues.append(f"Campos faltantes: {missing_fields}")
                
                # Verificar rangos válidos
                if tx_data.get('age', 0) < 0 or tx_data.get('age', 0) > 120:
                    issues.append(f"Edad inválida: {tx_data.get('age')}")
                
                if tx_data.get('amount', 0) <= 0:
                    issues.append(f"Monto inválido: {tx_data.get('amount')}")
                
                if tx_data.get('income', 0) <= 0:
                    issues.append(f"Ingresos inválidos: {tx_data.get('income')}")
                
                valid_records += 1
                
            except json.JSONDecodeError:
                issues.append("Registro con formato JSON inválido")
        
        # Calcular score de calidad
        total_records = len(transactions)
        data_quality_score = (valid_records / total_records) * 100 if total_records > 0 else 100
        
        quality_report = {
            'data_quality_score': round(data_quality_score, 2),
            'issues': issues[:10],  # Limitar a 10 issues
            'total_records': total_records,
            'valid_records': valid_records,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"Reporte de calidad: {quality_report}")
        return quality_report
        
    except Exception as e:
        print(f"Error verificando calidad de datos: {e}")
        raise e

def generate_alerts():
    """Generar alertas basadas en métricas"""
    try:
        # Obtener métricas del task anterior
        metrics = context['task_instance'].xcom_pull(task_ids='collect_system_metrics')
        quality_report = context['task_instance'].xcom_pull(task_ids='check_data_quality')
        
        alerts = []
        
        # Alertas basadas en métricas
        if metrics['fraud_rate'] > 20:
            alerts.append({
                'type': 'high_fraud_rate',
                'message': f'Tasa de fraude alta: {metrics["fraud_rate"]}%',
                'severity': 'warning',
                'timestamp': datetime.now().isoformat()
            })
        
        if metrics['avg_amount'] > 10000:
            alerts.append({
                'type': 'high_transaction_amount',
                'message': f'Monto promedio alto: ${metrics["avg_amount"]}',
                'severity': 'info',
                'timestamp': datetime.now().isoformat()
            })
        
        if quality_report['data_quality_score'] < 80:
            alerts.append({
                'type': 'data_quality_issue',
                'message': f'Calidad de datos baja: {quality_report["data_quality_score"]}%',
                'severity': 'error',
                'timestamp': datetime.now().isoformat()
            })
        
        # Guardar alertas en Redis
        r = redis.from_url(REDIS_URL)
        if alerts:
            r.lpush('system_alerts', json.dumps(alerts))
            r.expire('system_alerts', 86400)  # Expirar en 24 horas
        
        print(f"Generadas {len(alerts)} alertas")
        return alerts
        
    except Exception as e:
        print(f"Error generando alertas: {e}")
        raise e

def update_dashboard_stats():
    """Actualizar estadísticas para el dashboard"""
    try:
        r = redis.from_url(REDIS_URL)
        
        # Obtener métricas
        metrics = context['task_instance'].xcom_pull(task_ids='collect_system_metrics')
        quality_report = context['task_instance'].xcom_pull(task_ids='check_data_quality')
        
        # Crear estadísticas para el dashboard
        dashboard_stats = {
            'system_health': {
                'total_transactions': metrics['total_transactions'],
                'fraud_rate': metrics['fraud_rate'],
                'avg_amount': metrics['avg_amount'],
                'avg_confidence': metrics['avg_confidence'],
                'data_quality_score': quality_report['data_quality_score']
            },
            'last_updated': datetime.now().isoformat(),
            'status': 'healthy' if quality_report['data_quality_score'] > 80 else 'warning'
        }
        
        # Guardar en Redis
        r.set('dashboard_stats', json.dumps(dashboard_stats))
        r.expire('dashboard_stats', 3600)  # Expirar en 1 hora
        
        print("Estadísticas del dashboard actualizadas")
        return dashboard_stats
        
    except Exception as e:
        print(f"Error actualizando estadísticas: {e}")
        raise e

# Definir tareas
collect_metrics_task = PythonOperator(
    task_id='collect_system_metrics',
    python_callable=collect_system_metrics,
    dag=dag,
)

check_quality_task = PythonOperator(
    task_id='check_data_quality',
    python_callable=check_data_quality,
    dag=dag,
)

generate_alerts_task = PythonOperator(
    task_id='generate_alerts',
    python_callable=generate_alerts,
    dag=dag,
)

update_dashboard_task = PythonOperator(
    task_id='update_dashboard_stats',
    python_callable=update_dashboard_stats,
    dag=dag,
)

# Definir dependencias
[collect_metrics_task, check_quality_task] >> generate_alerts_task
[collect_metrics_task, check_quality_task] >> update_dashboard_task
