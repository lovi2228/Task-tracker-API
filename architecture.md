# Task Tracker API – System Architecture

## 1. Architecture Overview

The Task Tracker API is a containerized full-stack application designed using a modular architecture.

It consists of the following major components:

1. Frontend
2. Backend REST API
3. PostgreSQL Database
4. Docker and Docker Compose
5. GitHub Actions CI/CD
6. Docker Hub
7. Microsoft Azure Infrastructure
8. Prometheus and Grafana Monitoring

The application is deployed on an Azure Ubuntu Virtual Machine using Docker Compose.

## 2. High-Level Architecture Diagram

```mermaid
flowchart TB
    U[Users / Web Browser]

    subgraph APP["Application Layer"]
        FE["Frontend<br/>HTML, CSS, JavaScript<br/>Port 8081"]
        API["FastAPI Backend<br/>Port 8000<br/>JWT Authentication"]
        DB[("PostgreSQL<br/>Port 5432")]
    end

    U --> FE
    FE <-->|REST API / HTTP| API
    API <-->|SQLAlchemy| DB

    subgraph CICD["CI/CD Pipeline"]
        GH["GitHub Repository"]
        GA["GitHub Actions"]
        DH["Docker Hub"]
        GH --> GA
        GA --> DH
    end

    DH --> AZ

    subgraph AZ["Microsoft Azure"]
        VM["Ubuntu 24.04 VM"]
        DC["Docker Compose"]
        VM --> DC
        DC --> FE
        DC --> API
        DC --> DB
    end

    subgraph MON["Monitoring"]
        PR["Prometheus"]
        NE["Node Exporter"]
        CA["cAdvisor"]
        GR["Grafana"]
        NE --> PR
        CA --> PR
        PR --> GR
    end

    VM -.-> NE
    DC -.-> CA
```

## 3. Application Layer

### 3.1 Frontend

The frontend is developed using:

- HTML
- CSS
- JavaScript

It provides the user interface for interacting with the Task Tracker application.

Responsibilities:

- User registration.
- User login.
- Sending authenticated API requests.
- Creating and managing tasks.
- Displaying task information.
- Communicating with the FastAPI backend.

**Frontend access:**

```text
http://PUBLIC_IP:8081
```

The frontend communicates with the backend through HTTP REST API requests.

### 3.2 Backend – FastAPI

The backend is developed using Python and FastAPI.

Responsibilities:

- Handling incoming HTTP requests.
- User registration and authentication.
- JWT token generation and verification.
- Password hashing and verification.
- Task CRUD operations.
- Search and filtering.
- Pagination.
- Database communication.
- Request validation.

**Backend access:**

```text
http://PUBLIC_IP:8000
```

**Swagger documentation:**

```text
http://PUBLIC_IP:8000/docs
```

**Health check:**

```text
http://PUBLIC_IP:8000/health
```

### 3.3 Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API as FastAPI
    participant DB as PostgreSQL

    User->>Frontend: Enter login credentials
    Frontend->>API: POST /login
    API->>DB: Retrieve user information
    DB-->>API: User record and password hash
    API->>API: Verify password
    API->>API: Generate JWT
    API-->>Frontend: Return access token
    Frontend-->>User: Login successful

    User->>Frontend: Request protected task
    Frontend->>API: Request with Bearer token
    API->>API: Verify JWT
    API->>DB: Retrieve authorized user's tasks
    DB-->>API: Task information
    API-->>Frontend: Return response
```

## 4. Database Layer

The application uses PostgreSQL as its relational database.

**Database technologies:**

- PostgreSQL
- SQLAlchemy
- Alembic

Responsibilities:

- Store user information.
- Store hashed passwords.
- Store task information.
- Maintain relationships between users and tasks.
- Support database queries and transactions.

SQLAlchemy is used as the ORM for database operations.

Alembic manages database schema changes through version-controlled migrations.

**Database connection inside Docker:**

```text
db:5432
```

PostgreSQL is accessed internally by the backend through the Docker Compose network.

It is not intended to be publicly accessible.

## 5. Containerization Architecture

Docker is used to package the application and its dependencies into containers.

Docker Compose manages the application's services.

### Main Services

| Service | Responsibility |
|---|---|
| web | FastAPI application |
| db | PostgreSQL database |
| Frontend | Web interface, if included as a Compose service |
| Prometheus | Metrics collection |
| Grafana | Monitoring dashboards |
| Node Exporter | Linux host metrics |
| cAdvisor | Docker container metrics |

### Docker Responsibilities

- Application containerization.
- Consistent runtime environment.
- Service communication.
- Port mapping.
- Environment configuration.
- Persistent database storage.
- Container restart policies.

### Docker Networking

Docker Compose creates an internal network that allows services to communicate using their service names.

For example:

```text
FastAPI → db:5432 → PostgreSQL
```

### Persistent Storage

A Docker volume is configured for PostgreSQL data.

This ensures that database data can survive container recreation.

## 6. CI/CD Architecture

GitHub Actions is used for automating the application's delivery workflow.

### CI/CD Flow

```mermaid
flowchart LR
    A["Developer"] --> B["Git Push"]
    B --> C["GitHub Repository"]
    C --> D["GitHub Actions"]
    D --> E["Build Docker Image"]
    E --> F["Docker Hub"]
    F --> G["Azure VM"]
    G --> H["Docker Compose"]
    H --> I["Updated Application"]
```

### Pipeline Responsibilities

**GitHub**
- Stores source code.
- Tracks changes.
- Maintains project history.

**GitHub Actions**
- Executes configured workflows.
- Automates build and validation steps.
- Builds Docker images.
- Publishes images to Docker Hub.

**Docker Hub**
- Stores application images.
- Provides a central image registry.
- Allows the Azure VM to retrieve published images.

**Azure VM**
- Runs the application containers.
- Uses Docker Compose to manage services.
- Uses updated images during deployment.

## 7. Cloud Infrastructure – Microsoft Azure

The application is hosted on a Microsoft Azure Virtual Machine.

### Infrastructure Details

| Resource | Configuration |
|---|---|
| Cloud Provider | Microsoft Azure |
| Resource Group | task-tracker-api |
| VM Name | vm-task-tracker-dev |
| Region | Central India |
| OS | Ubuntu Server 24.04 LTS |
| Login User | azureuser |
| Container Runtime | Docker |
| Container Management | Docker Compose |

### VM Responsibilities

- Host the application containers.
- Run the PostgreSQL database container.
- Host monitoring services.
- Provide external application access.
- Support deployment and maintenance.

### SSH Access

```bash
ssh -i <PRIVATE_KEY_PATH> azureuser@<PUBLIC_IP>
```

### Application Directory

```bash
cd ~/task-tracker-api
```

## 8. Network and Port Architecture

The following table describes the expected service ports.

| Service | Host Port | Container/Service Port | Purpose |
|---|---:|---:|---|
| SSH | 22 | 22 | Remote VM access |
| Frontend | 8081 | Verify Compose mapping | Web interface |
| FastAPI | 8000 | 8000 | Backend REST API |
| PostgreSQL | Internal | 5432 | Database |
| Grafana | 3000 | 3000 | Monitoring dashboard |
| Prometheus | 9090 | 9090 | Metrics interface |
| Node Exporter | Internal | 9100 | Host metrics |
| cAdvisor | Internal | 8080 | Container metrics |

Note: The frontend is accessed on host port 8081. The exact container-side mapping and published monitoring ports should be checked against the active Docker Compose configuration.

### Network Security

Azure Network Security Groups control external network access to the VM.

Recommended access:

- SSH (22): Restrict to trusted IP addresses.
- Frontend (8081): Allow required web access.
- Backend (8000): Allow only the required application traffic.
- Grafana (3000): Restrict to trusted users/IP addresses.
- Prometheus (9090): Prefer private access.
- PostgreSQL (5432): Keep internal to Docker networking.
- Exporter ports: Keep internal where possible.

## 9. Monitoring and Observability

Monitoring is implemented using Prometheus, Grafana, Node Exporter and cAdvisor.

### 9.1 Prometheus

Prometheus collects metrics from configured exporters and stores them as time-series data.

Responsibilities:

- Scrape metrics from configured targets.
- Store time-series data.
- Query metrics using PromQL.
- Provide monitoring data to Grafana.

### 9.2 Node Exporter

Node Exporter collects Linux host-level metrics.

Examples:

- CPU utilization.
- Memory utilization.
- Disk usage.
- System uptime.
- Filesystem metrics.

### 9.3 cAdvisor

cAdvisor collects container-level resource metrics.

Examples:

- Container CPU consumption.
- Container memory consumption.
- Container resource utilization.

### 9.4 Grafana

Grafana connects to Prometheus as a data source.

Responsibilities:

- Visualize collected metrics.
- Display infrastructure dashboards.
- Monitor system resource consumption.
- Monitor container performance.

### Monitoring Data Flow

```mermaid
flowchart TD
    VM["Azure Ubuntu VM"]
    NE["Node Exporter"]
    CA["cAdvisor"]
    P["Prometheus"]
    G["Grafana"]
    U["Administrator"]

    VM --> NE
    VM --> CA
    NE --> P
    CA --> P
    P --> G
    G --> U
```

## 10. End-to-End Request Flow

1. A user opens the frontend using the Azure VM public IP and port 8081.
2. The frontend sends an HTTP request to the FastAPI backend.
3. FastAPI validates the request.
4. Authentication is verified where required.
5. The backend communicates with PostgreSQL through SQLAlchemy.
6. PostgreSQL returns the requested information.
7. FastAPI sends the response to the frontend.
8. The frontend displays the information to the user.

## 11. Deployment and Maintenance

Connect to the Azure VM:

```bash
ssh -i <PRIVATE_KEY_PATH> azureuser@<PUBLIC_IP>
```

Navigate to the project:

```bash
cd ~/task-tracker-api
```

Check containers:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Update images when using the image-based deployment configuration:

```bash
docker compose pull
docker compose up -d
```

Check resource utilization:

```bash
docker stats
```

Check disk utilization:

```bash
df -h
```

Check memory utilization:

```bash
free -h
```

## 12. Security and Reliability

The architecture incorporates the following practices:

- Password hashing.
- JWT-based authentication.
- User-specific authorization.
- Environment-based configuration.
- Persistent PostgreSQL storage.
- Docker service isolation.
- Restricted network access.
- Linux server administration.
- Container restart policies.
- Infrastructure and container monitoring.

## 13. Conclusion

The Task Tracker API demonstrates an end-to-end application delivery architecture combining backend development, database management, containerization, CI/CD automation, cloud infrastructure and monitoring.

The project provides practical experience in deploying and managing a containerized application on Microsoft Azure while monitoring its infrastructure and container resources using Prometheus and Grafana.

