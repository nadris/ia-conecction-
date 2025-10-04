const fraudDetectionService = require('../../lib/fraudDetection');

export default async function handler(req, res) {
  // Configurar CORS
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    res.status(200).end();
    return;
  }

  if (req.method === 'POST') {
    try {
      const transactionData = req.body;
      
      // Validar datos requeridos
      const requiredFields = ['name', 'age', 'gender', 'amount', 'income', 'transactionType'];
      const missingFields = requiredFields.filter(field => !transactionData[field]);
      
      if (missingFields.length > 0) {
        return res.status(400).json({
          error: 'Campos requeridos faltantes',
          missingFields
        });
      }

      // Validaciones adicionales
      if (transactionData.age < 0 || transactionData.age > 120) {
        return res.status(400).json({
          error: 'Edad inválida'
        });
      }

      if (transactionData.amount <= 0) {
        return res.status(400).json({
          error: 'Monto debe ser mayor a 0'
        });
      }

      if (transactionData.income <= 0) {
        return res.status(400).json({
          error: 'Ingresos deben ser mayores a 0'
        });
      }

      // Agregar timestamp
      transactionData.timestamp = new Date().toISOString();
      transactionData.timeOfDay = new Date().toISOString();

      // Realizar predicción de fraude
      const prediction = await fraudDetectionService.predictFraud(transactionData);
      
      // Guardar transacción
      const transactionId = await fraudDetectionService.saveTransaction(transactionData, prediction);

      res.status(200).json({
        success: true,
        transactionId,
        prediction,
        message: 'Transacción procesada exitosamente'
      });

    } catch (error) {
      console.error('Error procesando transacción:', error);
      res.status(500).json({
        error: 'Error interno del servidor',
        message: error.message
      });
    }
  } else if (req.method === 'GET') {
    try {
      const { limit = 100 } = req.query;
      const transactions = await fraudDetectionService.getRecentTransactions(parseInt(limit));
      
      res.status(200).json({
        success: true,
        transactions,
        count: transactions.length
      });
    } catch (error) {
      console.error('Error obteniendo transacciones:', error);
      res.status(500).json({
        error: 'Error interno del servidor',
        message: error.message
      });
    }
  } else {
    res.status(405).json({
      error: 'Método no permitido'
    });
  }
}
