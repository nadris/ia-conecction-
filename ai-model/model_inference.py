import redis
import json
import joblib
import pandas as pd
import numpy as np
from datetime import datetime

class FraudDetectionInference:
    def __init__(self, redis_url='redis://localhost:6379'):
        self.redis_client = redis.from_url(redis_url)
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.model_loaded = False
        
    def load_model_from_redis(self):
        """Carga el modelo desde Redis"""
        try:
            import io
            import base64
            
            model_data_str = self.redis_client.get('fraud_detection_model')
            if not model_data_str:
                print("Modelo no encontrado en Redis")
                return False
            
            model_data = json.loads(model_data_str)
            
            # Deserializar modelo y scaler desde base64
            model_bytes = base64.b64decode(model_data['model'])
            model_buffer = io.BytesIO(model_bytes)
            self.model = joblib.load(model_buffer)
            
            scaler_bytes = base64.b64decode(model_data['scaler'])
            scaler_buffer = io.BytesIO(scaler_bytes)
            self.scaler = joblib.load(scaler_buffer)
            
            self.feature_columns = model_data['feature_columns']
            self.model_loaded = True
            print("Modelo cargado exitosamente desde Redis")
            return True
            
        except Exception as e:
            print(f"Error cargando modelo desde Redis: {e}")
            return False
    
    def preprocess_transaction(self, transaction_data):
        """Preprocesa los datos de transacción para el modelo"""
        try:
            # Convertir a DataFrame
            df = pd.DataFrame([transaction_data])
            
            # Calcular características derivadas
            df['income_ratio'] = df['amount'] / df['income']
            
            # Crear grupos de edad
            df['age_group'] = pd.cut(df['age'], bins=[0, 25, 35, 50, 100], 
                                   labels=['young', 'adult', 'middle', 'senior'])
            
            # Crear categorías de monto
            df['amount_category'] = pd.cut(df['amount'], bins=[0, 100, 500, 1000, 5000, float('inf')], 
                                         labels=['low', 'medium', 'high', 'very_high', 'extreme'])
            
            # Codificar variables categóricas
            df = pd.get_dummies(df, columns=['transaction_type', 'location', 'age_group', 'amount_category'])
            
            # Asegurar que todas las columnas estén presentes
            for col in self.feature_columns:
                if col not in df.columns:
                    df[col] = 0
            
            # Reordenar columnas según el orden de entrenamiento
            df = df[self.feature_columns]
            
            return df
            
        except Exception as e:
            print(f"Error en preprocesamiento: {e}")
            return None
    
    def predict(self, transaction_data):
        """Realiza predicción de fraude"""
        if not self.model_loaded:
            if not self.load_model_from_redis():
                return self.fallback_prediction(transaction_data)
        
        try:
            # Preprocesar datos
            df = self.preprocess_transaction(transaction_data)
            if df is None:
                return self.fallback_prediction(transaction_data)
            
            # Escalar características
            X_scaled = self.scaler.transform(df)
            
            # Predecir
            prediction = self.model.predict(X_scaled)[0]
            probabilities = self.model.predict_proba(X_scaled)[0]
            
            # Obtener importancia de características
            feature_importance = dict(zip(self.feature_columns, self.model.feature_importances_))
            
            # Identificar características más importantes para esta predicción
            important_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:5]
            
            return {
                'is_fraud': bool(prediction),
                'fraud_probability': float(probabilities[1]),
                'confidence': float(max(probabilities)),
                'model_version': '1.0',
                'important_features': important_features,
                'timestamp': datetime.now().isoformat(),
                'model_source': 'redis'
            }
            
        except Exception as e:
            print(f"Error en predicción: {e}")
            return self.fallback_prediction(transaction_data)
    
    def fallback_prediction(self, transaction_data):
        """Predicción de respaldo basada en reglas simples"""
        amount = transaction_data.get('amount', 0)
        income = transaction_data.get('income', 1)
        age = transaction_data.get('age', 30)
        transaction_type = transaction_data.get('transactionType', 'domestic')
        location = transaction_data.get('location', 'low_risk_country')
        
        fraud_score = 0
        reasons = []
        
        # Reglas simples
        if amount > income * 0.5:
            fraud_score += 0.3
            reasons.append('Monto alto comparado con ingresos')
        
        if age < 18 or age > 80:
            fraud_score += 0.2
            reasons.append('Edad sospechosa')
        
        if amount > 10000:
            fraud_score += 0.2
            reasons.append('Transacción de alto valor')
        
        if transaction_type == 'international' and amount > 5000:
            fraud_score += 0.3
            reasons.append('Transacción internacional de alto valor')
        
        if location == 'high_risk_country':
            fraud_score += 0.2
            reasons.append('País de alto riesgo')
        
        is_fraud = fraud_score > 0.5
        
        return {
            'is_fraud': is_fraud,
            'fraud_probability': min(fraud_score, 1.0),
            'confidence': min(fraud_score, 1.0),
            'model_version': 'fallback',
            'reasons': reasons if reasons else ['Transacción normal'],
            'timestamp': datetime.now().isoformat(),
            'model_source': 'fallback'
        }
    
    def get_model_info(self):
        """Obtiene información del modelo"""
        try:
            model_data_str = self.redis_client.get('fraud_detection_model')
            if model_data_str:
                model_data = json.loads(model_data_str)
                return {
                    'version': model_data.get('version', 'unknown'),
                    'created_at': model_data.get('created_at', 'unknown'),
                    'metrics': model_data.get('metrics', {}),
                    'loaded': self.model_loaded
                }
            else:
                return {
                    'version': 'not_found',
                    'created_at': 'unknown',
                    'metrics': {},
                    'loaded': False
                }
        except Exception as e:
            return {
                'version': 'error',
                'created_at': 'unknown',
                'metrics': {},
                'loaded': False,
                'error': str(e)
            }

# Función de utilidad para usar desde otros servicios
def predict_fraud(transaction_data, redis_url='redis://localhost:6379'):
    """Función de conveniencia para predicción de fraude"""
    inference = FraudDetectionInference(redis_url)
    return inference.predict(transaction_data)

# Servidor HTTP para el modelo de IA
from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback

app = Flask(__name__)
CORS(app)  # Habilitar CORS para todas las rutas

# Crear instancia global de inferencia
inference = None

def initialize_model():
    global inference
    inference = FraudDetectionInference(redis_url='redis://redis:6379')
    
    # Intentar cargar desde Redis primero
    if inference.load_model_from_redis():
        print("✅ Modelo de IA cargado desde Redis")
        return True
    
    # Si no está en Redis, cargar desde archivo local
    try:
        print("🔄 Cargando modelo desde archivo local...")
        inference.model = joblib.load('fraud_model.joblib')
        inference.model_loaded = True
        print("✅ Modelo de IA cargado desde archivo local")
        return True
    except Exception as e:
        print(f"❌ No se pudo cargar el modelo de IA: {e}")
        return False

@app.route('/predict', methods=['POST'])
def predict():
    try:
        if not inference or not inference.model_loaded:
            return jsonify({
                'success': False,
                'error': 'Modelo no cargado'
            }), 500

        data = request.get_json()
        
        # Validar datos requeridos
        required_fields = ['amount', 'age', 'income', 'transaction_type', 'location', 'gender']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Campo requerido faltante: {field}'
                }), 400

        # Realizar predicción
        result = inference.predict(data)
        
        return jsonify({
            'success': True,
            'prediction': result
        })
        
    except Exception as e:
        print(f"Error en predicción: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'model_loaded': inference.model_loaded if inference else False
    })

@app.route('/model_info', methods=['GET'])
def model_info():
    if not inference:
        return jsonify({'error': 'Modelo no inicializado'}), 500
    
    return jsonify(inference.get_model_info())

if __name__ == "__main__":
    print("🚀 Iniciando servidor del modelo de IA...")
    
    # Inicializar modelo
    if initialize_model():
        print("🌐 Iniciando servidor HTTP en puerto 5000...")
        app.run(host='0.0.0.0', port=5000, debug=False)
    else:
        print("❌ No se pudo inicializar el modelo, saliendo...")
        exit(1)
