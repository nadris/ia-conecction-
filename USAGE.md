# Guía de Uso - Sistema de Detección de Fraude

## Introducción

Este sistema de detección de fraude en tiempo real permite analizar transacciones financieras utilizando inteligencia artificial para identificar posibles actividades fraudulentas.

## Componentes del Sistema

### 1. Frontend (Next.js) - http://localhost:3000

**Propósito**: Interfaz de usuario para capturar datos de transacciones y mostrar resultados.

**Características**:
- Formulario intuitivo para ingresar datos del usuario
- Validación en tiempo real de campos
- Visualización inmediata de resultados de IA
- Diseño responsivo y moderno

**Campos del Formulario**:
- **Nombre Completo**: Identificación del usuario
- **Edad**: Rango de 1-120 años
- **Género**: Masculino, Femenino, Otro
- **Monto de Transacción**: Cantidad en dólares
- **Ingresos Mensuales**: Ingresos del usuario
- **Tipo de Transacción**: Nacional, Internacional, En línea, Cajero automático
- **Ubicación**: País de bajo/medio/alto riesgo

### 2. Dashboard Streamlit - http://localhost:8501

**Propósito**: Panel de control para monitorear el sistema en tiempo real.

**Características**:
- Métricas principales del sistema
- Gráficos interactivos de transacciones
- Análisis temporal de fraudes
- Estado del modelo de IA
- Tabla de transacciones recientes

**Secciones del Dashboard**:
- **Métricas Principales**: Total transacciones, tasa de fraude, monto promedio, confianza promedio
- **Distribución de Fraudes**: Gráfico circular mostrando transacciones válidas vs fraudulentas
- **Monto vs Confianza**: Gráfico de dispersión
- **Tendencia Temporal**: Análisis por hora del día
- **Transacciones Recientes**: Tabla con las últimas 20 transacciones

### 3. Airflow - http://localhost:8080

**Propósito**: Orquestación y automatización de tareas del sistema.

**Credenciales**:
- Usuario: `admin`
- Contraseña: `admin`

**DAGs Disponibles**:
- **fraud_detection_pipeline**: Reentrenamiento automático del modelo cada 6 horas
- **data_monitoring_pipeline**: Monitoreo de datos y estadísticas cada hora

## Flujo de Trabajo

### 1. Captura de Datos

1. Accede al frontend en http://localhost:3000
2. Completa el formulario con los datos del usuario:
   - Información personal (nombre, edad, género)
   - Datos financieros (monto, ingresos)
   - Contexto de la transacción (tipo, ubicación)
3. Haz clic en "Analizar Transacción"

### 2. Procesamiento con IA

El sistema automáticamente:
1. Valida los datos ingresados
2. Preprocesa la información para el modelo
3. Ejecuta el modelo de IA para detectar fraude
4. Calcula la confianza de la predicción
5. Genera razones para la decisión

### 3. Visualización de Resultados

**En el Frontend**:
- Muestra si la transacción es fraudulenta o válida
- Indica el nivel de confianza de la predicción
- Lista las razones específicas de la decisión
- Proporciona un ID único de transacción

**En el Dashboard**:
- Actualiza las métricas del sistema
- Agrega la transacción a los gráficos
- Actualiza las estadísticas en tiempo real

## Interpretación de Resultados

### Estados de Transacción

- **✅ TRANSACCIÓN VÁLIDA**: La IA considera que la transacción es legítima
- **🚨 FRAUDE DETECTADO**: La IA identifica indicadores de fraude

### Niveles de Confianza

- **0.0 - 0.3**: Baja confianza
- **0.3 - 0.7**: Confianza media
- **0.7 - 1.0**: Alta confianza

### Razones Comunes de Detección de Fraude

- Monto muy alto comparado con ingresos
- Transacciones internacionales de alto valor
- Actividad en países de alto riesgo
- Transacciones en horarios nocturnos
- Patrones de comportamiento sospechosos

## Monitoreo del Sistema

### Dashboard en Tiempo Real

1. Accede a http://localhost:8501
2. Observa las métricas principales:
   - **Total Transacciones**: Número total procesadas
   - **Tasa de Fraude**: Porcentaje de transacciones fraudulentas
   - **Monto Promedio**: Valor promedio de transacciones
   - **Confianza Promedio**: Confianza promedio del modelo

### Estado del Modelo de IA

En el sidebar del dashboard puedes ver:
- Estado del modelo (cargado/no cargado)
- Versión del modelo
- Métricas de rendimiento (Accuracy, ROC AUC)
- Fecha de última actualización

### Auto-actualización

El dashboard incluye:
- Actualización automática cada 30 segundos (opcional)
- Botón manual de actualización
- Cache inteligente para optimizar rendimiento

## Automatización con Airflow

### DAG de Reentrenamiento

**Frecuencia**: Cada 6 horas

**Tareas**:
1. Verificar conexión con Redis
2. Recolectar datos de transacciones
3. Generar datos sintéticos adicionales
4. Preparar datos para entrenamiento
5. Entrenar nuevo modelo
6. Validar modelo entrenado
7. Limpiar datos antiguos

### DAG de Monitoreo

**Frecuencia**: Cada hora

**Tareas**:
1. Recolectar métricas del sistema
2. Verificar calidad de datos
3. Generar alertas si es necesario
4. Actualizar estadísticas del dashboard

## Casos de Uso

### 1. Análisis Individual

Para analizar una transacción específica:
1. Usa el frontend para ingresar los datos
2. Revisa el resultado y las razones
3. Toma decisiones basadas en la información

### 2. Monitoreo Continuo

Para supervisar el sistema:
1. Mantén el dashboard abierto
2. Observa las tendencias en tiempo real
3. Revisa las alertas generadas por Airflow

### 3. Análisis de Patrones

Para identificar patrones de fraude:
1. Revisa los gráficos del dashboard
2. Analiza las transacciones por tipo
3. Observa las tendencias temporales

## Mejores Prácticas

### Para Usuarios

1. **Datos Precisos**: Ingresa información exacta para mejores resultados
2. **Contexto Completo**: Proporciona todos los detalles de la transacción
3. **Revisión Regular**: Monitorea el dashboard regularmente

### Para Administradores

1. **Monitoreo Continuo**: Revisa las métricas del sistema regularmente
2. **Mantenimiento del Modelo**: Verifica que el modelo se reentrene automáticamente
3. **Gestión de Datos**: Limpia datos antiguos periódicamente

## Solución de Problemas

### Problemas Comunes

1. **Frontend no responde**
   - Verifica que el backend esté ejecutándose
   - Revisa los logs: `docker-compose logs backend`

2. **Dashboard no muestra datos**
   - Verifica conexión con Redis
   - Ejecuta: `docker-compose exec redis redis-cli ping`

3. **Modelo no actualiza**
   - Verifica que Airflow esté ejecutándose
   - Revisa los DAGs en http://localhost:8080

### Comandos de Diagnóstico

```bash
# Verificar estado de servicios
docker-compose ps

# Ver logs de todos los servicios
docker-compose logs

# Probar el sistema
python scripts/test_system.py

# Verificar Redis
docker-compose exec redis redis-cli ping
```

## Personalización

### Modificar Reglas de Detección

Edita el archivo `backend/lib/fraudDetection.js` para ajustar las reglas de detección.

### Cambiar Frecuencia de Reentrenamiento

Modifica el archivo `airflow/dags/fraud_detection_dag.py` y cambia:
```python
schedule_interval=timedelta(hours=6)  # Cambiar a tu frecuencia deseada
```

### Personalizar Dashboard

Modifica `streamlit-dashboard/dashboard.py` para agregar nuevas visualizaciones o métricas.

## Soporte y Mantenimiento

### Logs Importantes

- **Backend**: `docker-compose logs backend`
- **Dashboard**: `docker-compose logs streamlit-dashboard`
- **Airflow**: `docker-compose logs airflow-webserver`
- **Redis**: `docker-compose logs redis`

### Backup de Datos

```bash
# Exportar datos de Redis
docker-compose exec redis redis-cli BGSAVE

# Copiar archivo de backup
docker cp <container-id>:/data/dump.rdb ./backup/
```

### Actualización del Sistema

```bash
# Detener servicios
docker-compose down

# Actualizar código
git pull

# Reconstruir y reiniciar
docker-compose up -d --build
```
