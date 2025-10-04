# 🤖 Sistema de Detección de Fraude con IA en Tiempo Real

Un sistema completo de detección de fraude que utiliza Inteligencia Artificial, Redis, Apache Airflow, Streamlit y Next.js para procesar transacciones en tiempo real y mostrar decisiones de IA instantáneas.

## 🚀 Características Principales

- **🧠 IA en Tiempo Real**: Análisis instantáneo de transacciones con modelo de Machine Learning
- **⚡ Procesamiento Rápido**: Respuesta en milisegundos usando Redis como caché
- **🔄 Reentrenamiento Automático**: Airflow reentrena el modelo cada 10 minutos y cada hora
- **📊 Dashboard Interactivo**: Visualización en tiempo real con Streamlit
- **🌐 Frontend Moderno**: Interfaz web con Bootstrap y Next.js
- **📈 Monitoreo Continuo**: Seguimiento de métricas y alertas automáticas

## 🏗️ Arquitectura del Sistema

```
Frontend (Next.js) → Modelo de IA (Flask) → Redis → Dashboard (Streamlit)
                           ↓
                    Airflow (Reentrenamiento)
```

## 🛠️ Tecnologías Utilizadas

### Backend & Frontend
- **Next.js 14** - Framework React para frontend y API
- **Node.js** - Runtime de JavaScript
- **Bootstrap 5** - Framework CSS para UI
- **FontAwesome** - Iconos

### Inteligencia Artificial
- **Python 3.9** - Lenguaje principal para IA
- **scikit-learn** - Machine Learning
- **pandas** - Manipulación de datos
- **numpy** - Computación numérica
- **Flask** - Servidor HTTP para modelo de IA
- **joblib** - Serialización de modelos

### Infraestructura
- **Redis** - Base de datos en memoria
- **Apache Airflow** - Orquestación de workflows
- **Docker & Docker Compose** - Containerización
- **Streamlit** - Dashboard interactivo

## 📦 Instalación Rápida

### Prerrequisitos
- Docker y Docker Compose
- Git

### Pasos de Instalación

1. **Clonar el repositorio**
```bash
git clone https://github.com/nadris/ia-conecction-.git
cd ia-conecction-
```

2. **Levantar todos los servicios**
```bash
docker-compose up -d
```

3. **Entrenar el modelo inicial**
```bash
docker-compose run --rm ai-model python train_model.py
```

4. **Acceder a las aplicaciones**
- Frontend: http://localhost:3000
- Dashboard: http://localhost:8501
- Airflow: http://localhost:8080
- Modelo de IA: http://localhost:5001

## 🎯 Uso del Sistema

### 1. Frontend (Análisis de Transacciones)
- Accede a http://localhost:3000
- Completa el formulario con datos de la transacción
- Obtén análisis instantáneo de fraude con IA
- Ve métricas de confianza y razones del análisis

### 2. Dashboard (Monitoreo)
- Accede a http://localhost:8501
- Visualiza transacciones en tiempo real
- Ve gráficos de distribución de fraudes
- Monitorea métricas del sistema

### 3. Airflow (Automatización)
- Accede a http://localhost:8080
- Usuario: `admin` / Contraseña: `admin`
- Activa los DAGs de reentrenamiento:
  - `frequent_model_retraining` (cada 10 minutos)
  - `fraud_detection_pipeline` (cada hora)

## 🔧 Configuración Avanzada

### Variables de Entorno
```bash
# Redis
REDIS_URL=redis://redis:6379

# Airflow
AIRFLOW__CORE__EXECUTOR=SequentialExecutor
AIRFLOW__CORE__SQL_ALCHEMY_CONN=sqlite:////tmp/airflow.db
```

### Estructura del Proyecto
```
├── backend/                 # Frontend Next.js
│   ├── pages/
│   │   ├── api/            # API endpoints
│   │   └── index.js        # Página principal
│   └── lib/                # Utilidades
├── ai-model/               # Modelo de IA
│   ├── train_model.py      # Entrenamiento
│   ├── model_inference.py  # Servidor Flask
│   └── requirements.txt    # Dependencias Python
├── airflow/                # Orquestación
│   ├── dags/               # DAGs de Airflow
│   └── requirements.txt    # Dependencias
├── streamlit-dashboard/    # Dashboard
│   ├── dashboard.py        # Aplicación Streamlit
│   └── requirements.txt    # Dependencias
└── docker-compose.yml      # Configuración Docker
```

## 📊 DAGs de Airflow

### 1. Reentrenamiento Frecuente (cada 10 minutos)
- **Nombre**: `frequent_model_retraining`
- **Función**: Reentrena modelo con datos recientes
- **Almacenamiento**: Guarda modelo con timestamp único
- **Limpieza**: Mantiene solo los últimos 10 modelos

### 2. Reentrenamiento Estándar (cada hora)
- **Nombre**: `fraud_detection_pipeline`
- **Función**: Reentrenamiento completo con validación
- **Datos**: Combina transacciones reales + sintéticas
- **Validación**: Accuracy > 70%, ROC AUC > 60%

## 🧠 Modelo de IA

### Algoritmo
- **Tipo**: Random Forest Classifier
- **Características**: 21+ features derivadas
- **Balanceo**: SMOTE para clases desbalanceadas
- **Métricas**: Accuracy ~95%, ROC AUC ~97%

### Features Utilizadas
- Datos básicos: edad, género, monto, ingresos
- Ratios: monto/ingresos, categorías de edad
- Contexto: tipo de transacción, ubicación, horario
- Features derivadas: grupos de edad, categorías de monto

## 📈 Monitoreo y Métricas

### Dashboard en Tiempo Real
- Transacciones por minuto
- Distribución de fraudes vs válidas
- Métricas de confianza promedio
- Tabla detallada de transacciones

### Logs y Alertas
- Logs detallados en cada componente
- Alertas de Airflow en caso de fallos
- Métricas de rendimiento del modelo
- Monitoreo de calidad de datos

## 🚀 Comandos Útiles

### Gestión de Servicios
```bash
# Levantar todos los servicios
docker-compose up -d

# Ver logs de un servicio
docker-compose logs -f [servicio]

# Reiniciar un servicio
docker-compose restart [servicio]

# Parar todos los servicios
docker-compose down
```

### Desarrollo
```bash
# Entrenar modelo manualmente
docker-compose run --rm ai-model python train_model.py

# Probar API del modelo
curl -X POST http://localhost:5001/predict \
  -H "Content-Type: application/json" \
  -d '{"amount":1000,"age":30,"income":4000,"transaction_type":"domestic","location":"low_risk_country","gender":"male"}'

# Limpiar datos de Redis
docker-compose exec redis redis-cli FLUSHALL
```

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👥 Autores

- **Adrian** - *Desarrollo inicial* - [nadris](https://github.com/nadris)

## 🙏 Agradecimientos

- scikit-learn por las herramientas de ML
- Apache Airflow por la orquestación
- Streamlit por el dashboard interactivo
- Next.js por el framework frontend

---

⭐ **¡Dale una estrella al proyecto si te gusta!** ⭐