const redisClient = require('./redis');

class FraudDetectionService {
  constructor() {
    this.modelKey = 'fraud_detection_model';
    this.transactionsKey = 'transactions';
    this.predictionsKey = 'predictions';
  }

  // Usar modelo de IA real para detección de fraude
  async predictFraud(transactionData) {
    try {
      // Intentar usar el modelo de IA real
      const aiModelResponse = await this.callAIModel(transactionData);
      if (aiModelResponse) {
        return aiModelResponse;
      }

      // Si falla, usar modelo por defecto
      console.log('Modelo de IA no disponible, usando modelo por defecto');
      return this.defaultFraudPrediction(transactionData);
      
    } catch (error) {
      console.error('Error en predicción de fraude:', error);
      return this.defaultFraudPrediction(transactionData);
    }
  }

  // Llamar al servicio del modelo de IA
  async callAIModel(transactionData) {
    try {
      const axios = require('axios');
      
      // Preparar datos para el modelo
      const modelInput = {
        amount: parseFloat(transactionData.amount),
        age: parseInt(transactionData.age),
        income: parseFloat(transactionData.income),
        transaction_type: transactionData.transactionType,
        location: transactionData.location,
        gender: transactionData.gender
      };

      // Llamar al servicio del modelo de IA
      const response = await axios.post('http://localhost:5001/predict', modelInput, {
        timeout: 5000
      });

      if (response.data && response.data.success) {
        return {
          isFraud: response.data.prediction.isFraud,
          confidence: response.data.prediction.confidence,
          fraudScore: response.data.prediction.fraudScore,
          reasons: response.data.prediction.reasons,
          timestamp: new Date().toISOString()
        };
      }

      return null;
    } catch (error) {
      console.log('Error llamando al modelo de IA:', error.message);
      return null;
    }
  }

  // Modelo por defecto basado en reglas
  defaultFraudPrediction(transactionData) {
    const { amount, age, income, transactionType, location } = transactionData;
    
    let fraudScore = 0;
    let reasons = [];

    // Reglas de detección de fraude
    if (amount > income * 0.5) {
      fraudScore += 0.3;
      reasons.push('Monto muy alto comparado con ingresos');
    }

    if (age < 18 || age > 80) {
      fraudScore += 0.2;
      reasons.push('Edad sospechosa');
    }

    if (amount > 10000) {
      fraudScore += 0.2;
      reasons.push('Transacción de alto valor');
    }

    if (transactionType === 'international' && amount > 5000) {
      fraudScore += 0.3;
      reasons.push('Transacción internacional de alto valor');
    }

    if (location === 'high_risk_country') {
      fraudScore += 0.2;
      reasons.push('País de alto riesgo');
    }

    const isFraud = fraudScore > 0.5;
    const confidence = Math.min(fraudScore, 1.0);

    return {
      isFraud,
      confidence,
      fraudScore,
      reasons: reasons.length > 0 ? reasons : ['Transacción normal'],
      timestamp: new Date().toISOString()
    };
  }

  // Predicción basada en reglas (más sofisticada)
  ruleBasedPrediction(transactionData) {
    const { amount, age, income, transactionType, location, timeOfDay } = transactionData;
    
    let fraudScore = 0;
    let reasons = [];

    // Análisis de monto vs ingresos
    const incomeRatio = amount / income;
    if (incomeRatio > 0.8) {
      fraudScore += 0.4;
      reasons.push('Monto excede 80% de ingresos mensuales');
    } else if (incomeRatio > 0.5) {
      fraudScore += 0.2;
      reasons.push('Monto alto comparado con ingresos');
    }

    // Análisis de edad
    if (age < 18) {
      fraudScore += 0.3;
      reasons.push('Usuario menor de edad');
    } else if (age > 75) {
      fraudScore += 0.1;
      reasons.push('Usuario de edad avanzada');
    }

    // Análisis de horario
    const hour = new Date(timeOfDay).getHours();
    if (hour >= 2 && hour <= 5) {
      fraudScore += 0.2;
      reasons.push('Transacción en horario nocturno');
    }

    // Análisis de tipo de transacción
    if (transactionType === 'international') {
      fraudScore += 0.1;
      if (amount > 3000) {
        fraudScore += 0.2;
        reasons.push('Transacción internacional de alto valor');
      }
    }

    // Análisis de ubicación
    if (location === 'high_risk_country') {
      fraudScore += 0.3;
      reasons.push('País de alto riesgo');
    }

    const isFraud = fraudScore > 0.6;
    const confidence = Math.min(fraudScore, 1.0);

    return {
      isFraud,
      confidence,
      fraudScore,
      reasons: reasons.length > 0 ? reasons : ['Transacción normal'],
      timestamp: new Date().toISOString(),
      modelVersion: 'rule-based-v1.0'
    };
  }

  // Guardar transacción en Redis
  async saveTransaction(transactionData, prediction) {
    try {
      const transactionId = `txn_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      
      const transactionRecord = {
        id: transactionId,
        ...transactionData,
        prediction,
        createdAt: new Date().toISOString()
      };

      // Guardar en lista de transacciones
      await redisClient.lpush(this.transactionsKey, transactionRecord);
      
      // Guardar predicción por separado
      await redisClient.set(`${this.predictionsKey}:${transactionId}`, prediction, 86400); // 24 horas

      return transactionId;
    } catch (error) {
      console.error('Error guardando transacción:', error);
      throw error;
    }
  }

  // Obtener transacciones recientes
  async getRecentTransactions(limit = 100) {
    try {
      return await redisClient.lrange(this.transactionsKey, 0, limit - 1);
    } catch (error) {
      console.error('Error obteniendo transacciones:', error);
      return [];
    }
  }

  // Obtener estadísticas
  async getStatistics() {
    try {
      const transactions = await this.getRecentTransactions(1000);
      
      const totalTransactions = transactions.length;
      const fraudTransactions = transactions.filter(t => t.prediction.isFraud).length;
      const fraudRate = totalTransactions > 0 ? (fraudTransactions / totalTransactions) * 100 : 0;
      
      const avgAmount = totalTransactions > 0 
        ? transactions.reduce((sum, t) => sum + t.amount, 0) / totalTransactions 
        : 0;

      const avgConfidence = totalTransactions > 0
        ? transactions.reduce((sum, t) => sum + t.prediction.confidence, 0) / totalTransactions
        : 0;

      return {
        totalTransactions,
        fraudTransactions,
        fraudRate: Math.round(fraudRate * 100) / 100,
        avgAmount: Math.round(avgAmount * 100) / 100,
        avgConfidence: Math.round(avgConfidence * 100) / 100,
        lastUpdated: new Date().toISOString()
      };
    } catch (error) {
      console.error('Error obteniendo estadísticas:', error);
      return {
        totalTransactions: 0,
        fraudTransactions: 0,
        fraudRate: 0,
        avgAmount: 0,
        avgConfidence: 0,
        lastUpdated: new Date().toISOString()
      };
    }
  }
}

module.exports = new FraudDetectionService();
