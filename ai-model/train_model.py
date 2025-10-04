import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
import joblib
import redis
import json
import os
from datetime import datetime

class FraudDetectionModel:
    def __init__(self, redis_url='redis://redis:6379'):
        self.redis_client = redis.from_url(redis_url)
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.model_metrics = {}
        
    def load_data(self, filename='fraud_data.csv'):
        """Carga los datos de entrenamiento"""
        if not os.path.exists(filename):
            print("Generando datos sintéticos...")
            from generate_synthetic_data import generate_synthetic_fraud_data, save_data_to_csv
            fraud_data = generate_synthetic_fraud_data(n_samples=10000, fraud_ratio=0.15)
            save_data_to_csv(fraud_data, filename)
        
        df = pd.read_csv(filename)
        print(f"Datos cargados: {df.shape}")
        print(f"Distribución de fraude: {df['is_fraud'].value_counts()}")
        
        return df
    
    def prepare_features(self, df):
        """Prepara las características para el modelo"""
        # Separar características y objetivo
        X = df.drop('is_fraud', axis=1)
        y = df['is_fraud']
        
        # Guardar nombres de columnas
        self.feature_columns = X.columns.tolist()
        
        # Aplicar escalado
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y
    
    def train_model(self, X, y):
        """Entrena el modelo de detección de fraude"""
        print("Entrenando modelo de detección de fraude...")
        
        # Dividir datos
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Aplicar SMOTE para balancear clases
        smote = SMOTE(random_state=42)
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)
        
        print(f"Datos de entrenamiento balanceados: {X_train_balanced.shape}")
        print(f"Distribución balanceada: {np.bincount(y_train_balanced)}")
        
        # Entrenar Random Forest
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced'
        )
        
        self.model.fit(X_train_balanced, y_train_balanced)
        
        # Evaluar modelo
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Calcular métricas
        self.model_metrics = {
            'accuracy': self.model.score(X_test, y_test),
            'roc_auc': roc_auc_score(y_test, y_pred_proba),
            'precision': classification_report(y_test, y_pred, output_dict=True),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'feature_importance': dict(zip(self.feature_columns, self.model.feature_importances_)),
            'training_date': datetime.now().isoformat()
        }
        
        print("\nMétricas del modelo:")
        print(f"Accuracy: {self.model_metrics['accuracy']:.4f}")
        print(f"ROC AUC: {self.model_metrics['roc_auc']:.4f}")
        print("\nReporte de clasificación:")
        print(classification_report(y_test, y_pred))
        
        return self.model_metrics
    
    def save_model_to_redis(self):
        """Guarda el modelo entrenado en Redis"""
        try:
            import io
            import base64
            
            # Serializar modelo usando joblib con buffer en memoria
            model_buffer = io.BytesIO()
            joblib.dump(self.model, model_buffer)
            model_bytes = model_buffer.getvalue()
            model_base64 = base64.b64encode(model_bytes).decode('utf-8')
            
            scaler_buffer = io.BytesIO()
            joblib.dump(self.scaler, scaler_buffer)
            scaler_bytes = scaler_buffer.getvalue()
            scaler_base64 = base64.b64encode(scaler_bytes).decode('utf-8')
            
            # Preparar datos para Redis
            model_data = {
                'model': model_base64,
                'scaler': scaler_base64,
                'feature_columns': self.feature_columns,
                'metrics': self.model_metrics,
                'version': '1.0',
                'created_at': datetime.now().isoformat()
            }
            
            # Guardar en Redis
            self.redis_client.set('fraud_detection_model', json.dumps(model_data, default=str))
            
            print("Modelo guardado exitosamente en Redis")
            return True
            
        except Exception as e:
            print(f"Error guardando modelo en Redis: {e}")
            return False
    
    def save_model_locally(self, filename='fraud_model.joblib'):
        """Guarda el modelo localmente"""
        try:
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_columns': self.feature_columns,
                'metrics': self.model_metrics
            }
            
            joblib.dump(model_data, filename)
            print(f"Modelo guardado localmente en {filename}")
            return True
            
        except Exception as e:
            print(f"Error guardando modelo localmente: {e}")
            return False
    
    def predict_fraud(self, transaction_data):
        """Predice si una transacción es fraudulenta"""
        try:
            # Convertir datos a DataFrame
            df = pd.DataFrame([transaction_data])
            
            # Aplicar transformaciones
            df['income_ratio'] = df['amount'] / df['income']
            df['age_group'] = pd.cut(df['age'], bins=[0, 25, 35, 50, 100], 
                                   labels=['young', 'adult', 'middle', 'senior'])
            df['amount_category'] = pd.cut(df['amount'], bins=[0, 100, 500, 1000, 5000, float('inf')], 
                                         labels=['low', 'medium', 'high', 'very_high', 'extreme'])
            
            # Codificar variables categóricas
            df = pd.get_dummies(df, columns=['transaction_type', 'location', 'age_group', 'amount_category'])
            
            # Asegurar que todas las columnas estén presentes
            for col in self.feature_columns:
                if col not in df.columns:
                    df[col] = 0
            
            # Reordenar columnas
            df = df[self.feature_columns]
            
            # Escalar características
            X_scaled = self.scaler.transform(df)
            
            # Predecir
            prediction = self.model.predict(X_scaled)[0]
            probability = self.model.predict_proba(X_scaled)[0]
            
            return {
                'is_fraud': bool(prediction),
                'fraud_probability': float(probability[1]),
                'confidence': float(max(probability)),
                'model_version': '1.0'
            }
            
        except Exception as e:
            print(f"Error en predicción: {e}")
            return {
                'is_fraud': False,
                'fraud_probability': 0.0,
                'confidence': 0.0,
                'error': str(e)
            }

def main():
    """Función principal para entrenar el modelo"""
    print("=== Entrenamiento del Modelo de Detección de Fraude ===")
    
    # Crear instancia del modelo
    fraud_model = FraudDetectionModel()
    
    # Cargar datos
    df = fraud_model.load_data()
    
    # Preparar características
    X, y = fraud_model.prepare_features(df)
    
    # Entrenar modelo
    metrics = fraud_model.train_model(X, y)
    
    # Guardar modelo
    fraud_model.save_model_to_redis()
    fraud_model.save_model_locally()
    
    print("\n=== Entrenamiento Completado ===")
    print("Modelo guardado en Redis y localmente")
    print(f"Métricas finales: {metrics['accuracy']:.4f} accuracy, {metrics['roc_auc']:.4f} ROC AUC")

if __name__ == "__main__":
    main()
