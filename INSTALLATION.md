# Guía de Instalación - Sistema de Detección de Fraude

## Prerrequisitos

Antes de instalar el sistema, asegúrate de tener instalado:

- **Docker** (versión 20.10 o superior)
- **Docker Compose** (versión 2.0 o superior)
- **Git** (para clonar el repositorio)

### Verificar Instalaciones

```bash
# Verificar Docker
docker --version

# Verificar Docker Compose
docker-compose --version

# Verificar Git
git --version
```

## Instalación Rápida

### 1. Clonar el Repositorio

```bash
git clone <tu-repositorio>
cd fraud-detection-system
```

### 2. Ejecutar Script de Configuración

```bash
# Hacer ejecutable el script
chmod +x scripts/setup.sh

# Ejecutar configuración automática
./scripts/setup.sh
```

### 3. Verificar Instalación

```bash
# Ejecutar pruebas del sistema
python scripts/test_system.py
```

## Instalación Manual

Si prefieres instalar manualmente:

### 1. Construir Imágenes Docker

```bash
docker-compose build
```

### 2. Iniciar Servicios

```bash
docker-compose up -d
```

### 3. Entrenar Modelo Inicial

```bash
docker-compose exec ai-model python train_model.py
```

### 4. Verificar Servicios

```bash
# Verificar que todos los servicios estén ejecutándose
docker-compose ps
```

## Acceso a los Servicios

Una vez instalado, puedes acceder a:

- **Frontend (Next.js)**: http://localhost:3000
- **Dashboard Streamlit**: http://localhost:8501
- **Airflow**: http://localhost:8080
  - Usuario: `admin`
  - Contraseña: `admin`

## Estructura del Proyecto

```
fraud-detection-system/
├── backend/                 # Backend con Node.js/Next.js
│   ├── pages/              # Páginas y API routes
│   ├── lib/                # Utilidades y servicios
│   └── components/         # Componentes React
├── ai-model/               # Modelo de IA
│   ├── train_model.py      # Script de entrenamiento
│   ├── model_inference.py  # Inferencia del modelo
│   └── generate_synthetic_data.py
├── airflow/                # Configuración de Airflow
│   ├── dags/               # DAGs de Airflow
│   └── plugins/            # Plugins personalizados
├── streamlit-dashboard/    # Dashboard en Streamlit
│   └── dashboard.py        # Aplicación principal
├── scripts/                # Scripts de utilidad
│   ├── setup.sh           # Configuración automática
│   ├── start.sh           # Inicio del sistema
│   └── test_system.py     # Pruebas del sistema
└── docker-compose.yml     # Orquestación de servicios
```

## Comandos Útiles

### Gestión de Servicios

```bash
# Iniciar todos los servicios
docker-compose up -d

# Detener todos los servicios
docker-compose down

# Ver logs en tiempo real
docker-compose logs -f

# Reiniciar un servicio específico
docker-compose restart <nombre-servicio>
```

### Mantenimiento

```bash
# Limpiar contenedores e imágenes no utilizadas
docker system prune -a

# Ver uso de recursos
docker stats

# Acceder a un contenedor específico
docker-compose exec <nombre-servicio> bash
```

### Desarrollo

```bash
# Reconstruir una imagen específica
docker-compose build <nombre-servicio>

# Ejecutar comandos en el contenedor de IA
docker-compose exec ai-model python train_model.py

# Ver logs de un servicio específico
docker-compose logs -f <nombre-servicio>
```

## Solución de Problemas

### Problemas Comunes

1. **Puerto ya en uso**
   ```bash
   # Verificar qué proceso usa el puerto
   lsof -i :3000
   
   # Cambiar puerto en docker-compose.yml
   ```

2. **Redis no responde**
   ```bash
   # Verificar estado de Redis
   docker-compose exec redis redis-cli ping
   
   # Reiniciar Redis
   docker-compose restart redis
   ```

3. **Modelo no se carga**
   ```bash
   # Reentrenar modelo
   docker-compose exec ai-model python train_model.py
   ```

4. **Airflow no inicia**
   ```bash
   # Verificar logs de Airflow
   docker-compose logs airflow-webserver
   
   # Reinicializar base de datos
   docker-compose exec airflow-webserver airflow db init
   ```

### Logs y Debugging

```bash
# Ver todos los logs
docker-compose logs

# Ver logs de un servicio específico
docker-compose logs backend

# Seguir logs en tiempo real
docker-compose logs -f streamlit-dashboard
```

## Configuración Avanzada

### Variables de Entorno

Puedes personalizar el sistema modificando las variables de entorno en `docker-compose.yml`:

```yaml
environment:
  - REDIS_URL=redis://redis:6379
  - NODE_ENV=development
  - AIRFLOW__CORE__EXECUTOR=LocalExecutor
```

### Personalización de Puertos

Para cambiar los puertos, modifica el archivo `docker-compose.yml`:

```yaml
ports:
  - "3001:3000"  # Cambiar puerto del frontend a 3001
```

## Soporte

Si encuentras problemas:

1. Revisa los logs: `docker-compose logs`
2. Verifica que todos los servicios estén ejecutándose: `docker-compose ps`
3. Ejecuta las pruebas: `python scripts/test_system.py`
4. Consulta la documentación en el README.md

## Actualizaciones

Para actualizar el sistema:

```bash
# Detener servicios
docker-compose down

# Actualizar código
git pull

# Reconstruir imágenes
docker-compose build

# Reiniciar servicios
docker-compose up -d
```
