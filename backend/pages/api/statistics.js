const fraudDetectionService = require('../../lib/fraudDetection');

export default async function handler(req, res) {
  // Configurar CORS
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    res.status(200).end();
    return;
  }

  if (req.method === 'GET') {
    try {
      const statistics = await fraudDetectionService.getStatistics();
      
      res.status(200).json({
        success: true,
        statistics
      });
    } catch (error) {
      console.error('Error obteniendo estadísticas:', error);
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
