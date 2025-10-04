import { useState } from 'react';
import Head from 'next/head';

export default function Home() {
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    gender: '',
    amount: '',
    income: '',
    transactionType: 'domestic',
    location: 'low_risk_country'
  });
  
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      // Llamar directamente al modelo de IA
      const aiResponse = await fetch('http://localhost:5001/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          amount: parseFloat(formData.amount),
          age: parseInt(formData.age),
          income: parseFloat(formData.income),
          transaction_type: formData.transactionType,
          location: formData.location,
          gender: formData.gender
        }),
      });

      const aiData = await aiResponse.json();

      if (aiData.success) {
        // También guardar en el backend para estadísticas
        const backendResponse = await fetch('/api/transactions', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            ...formData,
            aiPrediction: aiData.prediction
          }),
        });

        const backendData = await backendResponse.json();

        if (backendData.success) {
          setResult({
            ...backendData,
            aiPrediction: aiData.prediction
          });
        } else {
          // Si falla el backend, mostrar solo el resultado de IA
          setResult({
            success: true,
            transactionId: `ai_${Date.now()}`,
            prediction: aiData.prediction,
            message: 'Análisis de IA completado (sin guardado en backend)'
          });
        }
      } else {
        setError(aiData.error || 'Error en el análisis de IA');
      }
    } catch (err) {
      setError('Error de conexión con el modelo de IA');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Head>
        <title>Detección Fraude - IA en Tiempo Real</title>
        <meta name="description" content="Sistema avanzado de detección de fraude con IA en tiempo real" />
        <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
        <style jsx global>{`
          body {
            font-family: 'Poppins', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
          }
          .hero-section {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            position: relative;
            overflow: hidden;
          }
          .hero-section::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 100" fill="white" opacity="0.1"><polygon points="0,100 1000,0 1000,100"/></svg>');
            background-size: cover;
          }
          .glass-card {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.2);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
          }
          .form-control {
            border: 2px solid #e9ecef;
            border-radius: 15px;
            padding: 15px 20px;
            font-size: 16px;
            transition: all 0.3s ease;
            background: rgba(255, 255, 255, 0.8);
          }
          .form-control:focus {
            border-color: #764ba2;
            box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
            background: rgba(255, 255, 255, 1);
          }
          .form-label {
            font-weight: 600;
            color: #495057;
            margin-bottom: 8px;
            font-size: 14px;
          }
          .btn-primary {
            background: linear-gradient(135deg, #764ba2 0%, #764ba2 100%);
            border: none;
            border-radius: 15px;
            padding: 15px 40px;
            font-size: 18px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
          }
          .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
            background: linear-gradient(135deg, #764ba2 0%, #6a4190 100%);
          }
          .btn-primary:disabled {
            transform: none;
            opacity: 0.7;
          }
          .result-card {
            border-radius: 20px;
            border: none;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            overflow: hidden;
          }
          .status-badge {
            font-size: 16px;
            padding: 10px 20px;
            border-radius: 25px;
          }
          .metric-card {
            background: rgba(255, 255, 255, 0.9);
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease;
          }
          .metric-card:hover {
            transform: translateY(-5px);
          }
          .pulse {
            animation: pulse 2s infinite;
          }
          @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
          }
          .fade-in {
            animation: fadeIn 0.8s ease-in;
          }
          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
          }
        `}</style>
      </Head>

      {/* Hero Section */}

      <div className="container py-5">
        {/* Main Form Card */}
        <div className="row justify-content-center">
          <div className="col-lg-10 col-xl-8">
            <div className="card glass-card border-0 shadow-lg fade-in">
              <div className="card-body p-5">
                <div className="text-center mb-5">
                  <h2 className="h1 fw-bold text-dark mb-3">
                    🤖 Análisis de Transacción con IA
                  </h2>
                  <p className="text-muted fs-5">
                    Análisis instantáneo con modelo de IA en tiempo real
                  </p>
                  <div className="alert alert-info d-inline-flex align-items-center" role="alert">
                    <i className="fas fa-robot me-2"></i>
                    <strong>Conectado</strong>
                  </div>
                </div>

                <form onSubmit={handleSubmit}>
                  <div className="row g-4">
                    {/* Nombre */}
                    <div className="col-md-6">
                      <div className="mb-3">
                        <label className="form-label">
                          Nombre Completo
                        </label>
                        <input
                          type="text"
                          name="name"
                          value={formData.name}
                          onChange={handleInputChange}
                          required
                          placeholder=""
                          className="form-control"
                        />
                      </div>
                    </div>

                    {/* Edad */}
                    <div className="col-md-6">
                      <div className="mb-3">
                        <label className="form-label">
                          Edad
                        </label>
                        <input
                          type="number"
                          name="age"
                          value={formData.age}
                          onChange={handleInputChange}
                          required
                          min="1"
                          max="120"
                          placeholder=""
                          className="form-control"
                        />
                      </div>
                    </div>

                    {/* Género */}
                    <div className="col-md-6">
                      <div className="mb-3">
                        <label className="form-label">
                          Género
                        </label>
                        <select
                          name="gender"
                          value={formData.gender}
                          onChange={handleInputChange}
                          required
                          className="form-control"
                        >
                          <option value="">Selecciona...</option>
                          <option value="male">Masculino</option>
                          <option value="female">Femenino</option>
                          <option value="other">Otro</option>
                        </select>
                      </div>
                    </div>

                    {/* Monto */}
                    <div className="col-md-6">
                      <div className="mb-3">
                        <label className="form-label">
                          💰 Monto
                        </label>
                        <input
                          type="number"
                          name="amount"
                          value={formData.amount}
                          onChange={handleInputChange}
                          required
                          min="0.01"
                          step="0.01"
                          placeholder=""
                          className="form-control"
                        />
                      </div>
                    </div>

                    {/* Ingresos */}
                    <div className="col-md-6">
                      <div className="mb-3">
                        <label className="form-label">
                           Ingresos Mensuales 
                        </label>
                        <input
                          type="number"
                          name="income"
                          value={formData.income}
                          onChange={handleInputChange}
                          required
                          min="0.01"
                          step="0.01"
                          placeholder=""
                          className="form-control"
                        />
                      </div>
                    </div>

                    {/* Tipo de Transacción */}
                    <div className="col-md-6">
                      <div className="mb-3">
                        <label className="form-label">
                          Tipo de Transacción
                        </label>
                        <select
                          name="transactionType"
                          value={formData.transactionType}
                          onChange={handleInputChange}
                          required
                          className="form-control"
                        >
                          <option value="domestic">🏠 Nacional</option>
                          <option value="international">🌍 Internacional</option>
                          <option value="online">💻 En línea</option>
                          <option value="atm">🏧 Cajero automático</option>
                        </select>
                      </div>
                    </div>

                    {/* Ubicación */}
                    <div className="col-md-12">
                      <div className="mb-3">
                        <label className="form-label">
                          Ubicación (Nivel de Riesgo)
                        </label>
                        <select
                          name="location"
                          value={formData.location}
                          onChange={handleInputChange}
                          required
                          className="form-control"
                        >
                          <option value="low_risk_country">🟢 País de bajo riesgo</option>
                          <option value="medium_risk_country">🟡 País de riesgo medio</option>
                          <option value="high_risk_country">🔴 País de alto riesgo</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* Submit Button */}
                  <div className="text-center mt-5">
                    <button
                      type="submit"
                      disabled={loading}
                      className="btn btn-primary btn-lg px-5 py-3"
                    >
                      {loading ? (
                        <>
                          <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                          Analizando con IA...
                        </>
                      ) : (
                        <>
                          Analizar Transacción
                        </>
                      )}
                    </button>
                  </div>
                </form>

                {/* Error Alert */}
                {error && (
                  <div className="alert alert-danger mt-4 fade-in" role="alert">
                    <h5 className="alert-heading">
                      <i className="fas fa-exclamation-triangle me-2"></i>
                      Error en el Análisis
                    </h5>
                    <p className="mb-0">{error}</p>
                  </div>
                )}

                {/* Result Card */}
                {result && (
                  <div className={`card result-card mt-5 fade-in ${
                    result.prediction.isFraud ? 'border-danger' : 'border-success'
                  }`}>
                    <div className={`card-header py-4 ${
                      result.prediction.isFraud ? 'bg-danger text-white' : 'bg-success text-white'
                    }`}>
                      <div className="row align-items-center">
                        <div className="col-md-8">
                          <h3 className="h4 mb-0">
                            <i className={`fas fa-${result.prediction.isFraud ? 'exclamation-triangle' : 'check-circle'} me-2`}></i>
                            Resultado del Análisis
                          </h3>
                          <small>Análisis completado en tiempo real</small>
                        </div>
                        <div className="col-md-4 text-end">
                          <span className={`badge ${
                            result.prediction.isFraud ? 'bg-light text-danger' : 'bg-light text-success'
                          } status-badge`}>
                            {result.prediction.isFraud ? '🚨 FRAUDE' : '✅ VÁLIDA'}
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="card-body p-4">
                      <div className="row g-4 mb-4">
                        <div className="col-md-3">
                          <div className="metric-card">
                            <div className={`h2 mb-2 ${
                              result.prediction.isFraud ? 'text-danger' : 'text-success'
                            }`}>
                              {result.prediction.isFraud ? '🚨 FRAUDE' : '✅ VÁLIDA'}
                            </div>
                            <small className="text-muted">Decisión IA</small>
                          </div>
                        </div>
                        <div className="col-md-3">
                          <div className="metric-card">
                            <div className="h2 mb-2 text-primary">
                              {(result.prediction.confidence * 100).toFixed(1)}%
                            </div>
                            <small className="text-muted">Confianza IA</small>
                          </div>
                        </div>
                        <div className="col-md-3">
                          <div className="metric-card">
                            <div className="h3 text-danger">
                              {(result.prediction.fraudScore * 100).toFixed(1)}%
                            </div>
                            <small className="text-muted">Puntuación Fraude</small>
                          </div>
                        </div>
                        <div className="col-md-3">
                          <div className="metric-card">
                            <div className="h4 mb-2 text-dark">
                              #{result.transactionId.slice(-8)}
                            </div>
                            <small className="text-muted">ID Transacción</small>
                          </div>
                        </div>
                      </div>

                      <div className="row g-4 mb-4">
                        <div className="col-md-6">
                          <div className="metric-card">
                            <h5 className="text-dark mb-2">Timestamp</h5>
                            <div className="text-muted">
                              {new Date(result.prediction.timestamp).toLocaleString()}
                            </div>
                          </div>
                        </div>
                        <div className="col-md-6">
                          <div className="metric-card">
                            <h5 className="text-dark mb-2">Fuente del Análisis</h5>
                            <div className="text-success">
                              <i className="fas fa-robot me-2"></i>
                              Modelo de IA en Tiempo Real
                            </div>
                          </div>
                        </div>
                      </div>

                      {result.prediction.reasons && result.prediction.reasons.length > 0 && (
                        <div className="metric-card">
                          <h5 className="text-dark mb-3">
                            <i className="fas fa-brain me-2 text-primary"></i>
                            Análisis del Modelo de IA
                          </h5>
                          <ul className="list-unstyled">
                            {result.prediction.reasons.map((reason, index) => (
                              <li key={index} className="mb-2">
                                <i className="fas fa-circle text-primary me-2" style={{fontSize: '8px'}}></i>
                                {reason}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Statistics Footer */}
      </div>
    </>
  );
}