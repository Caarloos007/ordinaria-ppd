# Plataforma Backend para Hackathon

## Descripción General

Este proyecto implementa una plataforma backend escalable para un hackathon de programación donde miles de equipos suben soluciones continuamente y el sistema debe:

* recibir submissions
* compilar código
* ejecutar tests
* actualizar rankings
* notificar cambios en tiempo real
* soportar picos extremos de tráfico

La arquitectura está diseñada para tolerar aumentos masivos de carga durante las últimas horas del evento sin perder submissions ni degradar el sistema.

---

# Arquitectura

La plataforma sigue una arquitectura distribuida orientada a eventos.

```text
Cliente
  ↓
API FastAPI
  ↓
Kafka Queue
  ↓
Workers de Compilación/Test
  ↓
Kafka Results Topic
  ↓
Servicio Leaderboard (Redis)
  ↓
Servidor WebSocket
  ↓
Espectadores
```

---

# Componentes

## 1. API (`api.py`)

Recibe submissions y las publica en Kafka.

Responsabilidades:

* validación de requests
* recepción de código
* persistencia en cola durable
* respuesta inmediata

La API nunca compila código directamente, evitando bloqueos durante picos de tráfico.

---

## 2. Worker (`worker.py`)

Consume submissions desde Kafka y ejecuta los tests de forma asíncrona.

Responsabilidades:

* ejecución aislada
* compilación y testing
* captura de logs
* medición de tiempo
* publicación de resultados

---

## 3. Servicio de Leaderboard (`leaderboard.py`)

Consume resultados y actualiza el ranking usando Redis.

Responsabilidades:

* cálculo de puntuaciones
* mantenimiento del ranking
* acceso rápido al top de equipos

Redis Sorted Sets permite actualizaciones eficientes con complejidad O(log N).

---

## 4. WebSocket Server (`websocket_server.py`)

Envía actualizaciones en tiempo real a los espectadores conectados.

Responsabilidades:

* gestión de conexiones
* broadcasting realtime
* actualización continua del leaderboard

---

# Instalación

## 1. Clonar repositorio

```bash
git clone <repositorio>
cd hackathon-backend
```

---

## 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

# Requisitos de Infraestructura

Debes tener ejecutándose:

* Kafka
* Redis
* Python 3.11+

---

# Ejecutar Kafka

Ejemplo usando Docker:

```bash
docker run -d \
  --name kafka \
  -p 9092:9092 \
  apache/kafka:latest
```

---

# Ejecutar Redis

```bash
docker run -d \
  --name redis \
  -p 6379:6379 \
  redis:latest
```

---

# Ejecución de Servicios

## Iniciar API

```bash
uvicorn api:app --reload
```

---

## Iniciar Worker

```bash
python worker.py
```

Puedes lanzar múltiples workers para escalar horizontalmente.

---

## Iniciar Servicio de Leaderboard

```bash
python leaderboard.py
```

---

## Iniciar WebSocket Server

```bash
python websocket_server.py
```

---

# Test de Carga

El proyecto incluye benchmarking con Locust.

Ejecutar:

```bash
locust -f locustfile.py
```

Abrir:

```text
http://localhost:8089
```

Configuración recomendada:

* 1000+ usuarios concurrentes
* spawn rate: 100/s

---

# Benchmark

También se incluye:

```bash
python benchmark_sync.py
```

Este benchmark compara:

* arquitectura síncrona
* arquitectura asíncrona basada en workers

utilizando `time.perf_counter()`.

---

# Análisis Técnico

## ¿Por qué Kafka?

Kafka fue elegido porque el sistema debe soportar aumentos masivos de tráfico durante las últimas horas del hackathon.

Ventajas principales:

* persistencia durable
* tolerancia a fallos
* replay de eventos
* desacoplamiento entre servicios
* absorción de bursts de tráfico

Sin una arquitectura basada en colas, la API colapsaría bajo carga extrema.

---

## ¿Por qué Workers Asíncronos?

La compilación y ejecución de tests son operaciones costosas en CPU.

Ejecutarlas directamente en la API provocaría:

* bloqueo de requests
* aumento de latencia
* pérdida de throughput
* caídas en cascada

Separar procesamiento y recepción permite escalar ambos componentes independientemente.

---

## ¿Por qué Redis Sorted Sets?

El leaderboard requiere operaciones extremadamente rápidas.

Redis Sorted Sets ofrece:

* actualizaciones O(log N)
* acceso instantáneo al top ranking
* almacenamiento en memoria
* baja latencia

Esto evita queries SQL pesadas constantemente.

---

## ¿Por qué WebSockets?

Miles de espectadores necesitan actualizaciones en tiempo real.

Usar polling generaría:

* demasiadas requests
* sobrecarga innecesaria
* alto consumo de ancho de banda

WebSockets permite broadcasting eficiente y baja latencia.

---

## Estrategia de Escalabilidad

La arquitectura permite escalado horizontal.

Componentes escalables:

* múltiples APIs
* múltiples workers
* múltiples servidores websocket

Kafka actúa como buffer central durante picos extremos.

---

## Aislamiento de Fallos

La arquitectura desacopla los componentes.

Ejemplos:

* si falla el leaderboard, las submissions siguen entrando
* si cae websocket, los workers siguen funcionando
* si un worker muere, Kafka conserva el mensaje

Esto evita pérdida de datos y mejora resiliencia.

---

# Decisiones Técnicas Demostradas

Esta implementación demuestra:

* arquitectura orientada a eventos
* procesamiento asíncrono
* diseño distribuido
* escalabilidad horizontal
* realtime systems
* colas durables
* tolerancia a fallos
* desacoplamiento de servicios
* benchmarking y load testing

---

# Posibles Mejoras

En producción podrían añadirse:

* Kubernetes
* autoscaling
* Firecracker microVMs
* observabilidad con Prometheus/Grafana
* tracing distribuido
* CI/CD
* sharding de Kafka
* CDN para leaderboard público
* autenticación JWT
* rate limiting
* sandboxing avanzado

---

# Tecnologías Utilizadas

* Python
* FastAPI
* Kafka
* Redis
* WebSockets
* Pytest
* Locust
