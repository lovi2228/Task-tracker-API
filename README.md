# Task Tracker API – Cloud Deployment & DevOps Automation

A full-stack Task Management application built using Python FastAPI, PostgreSQL and Docker, deployed on Microsoft Azure with CI/CD automation and infrastructure monitoring.

## Project Overview

The Task Tracker API allows users to register, authenticate and manage their personal tasks through a RESTful API and a simple web frontend.

The application is containerized using Docker and Docker Compose, deployed on an Azure Ubuntu Virtual Machine, and monitored using Prometheus and Grafana.

The project demonstrates an end-to-end workflow covering backend development, database management, containerization, CI/CD, cloud deployment and monitoring.

## Architecture

The project follows a containerized, multi-service architecture.

**Application flow:**

1. Users access the frontend through a web browser.
2. The frontend communicates with the FastAPI backend through REST APIs.
3. FastAPI handles authentication, authorization and task operations.
4. PostgreSQL stores user and task information.
5. Docker Compose manages the application and database containers.
6. GitHub Actions automates the CI/CD workflow.
7. Docker Hub stores the built application images.
8. Microsoft Azure hosts the application on an Ubuntu virtual machine.
9. Prometheus collects infrastructure and container metrics.
10. Grafana visualizes monitoring metrics through dashboards.

## Features

### Authentication and Authorization
- User registration and login.
- JWT-based authentication.
- Secure password hashing.
- User-specific task access.
- Protected API endpoints.

### Task Management
- Create new tasks.
- Retrieve all tasks.
- Retrieve individual tasks.
- Update and delete tasks.
- Search and filter tasks.
- Task priority management.
- Task completion status.
- Pagination using skip and limit parameters.

### Database Management
- PostgreSQL relational database.
- SQLAlchemy ORM.
- Alembic database migrations.
- Persistent database storage using Docker volumes.

### DevOps and Deployment
- Docker containerization.
- Docker Compose multi-container orchestration.
- Git and GitHub version control.
- GitHub Actions CI/CD workflow.
- Docker Hub image repository.
- Microsoft Azure VM deployment.
- Ubuntu Linux administration.

### Monitoring and Observability
- Prometheus metrics collection.
- Grafana dashboards.
- Node Exporter for Linux system metrics.
- cAdvisor for Docker container metrics.
- CPU, memory and disk utilization monitoring.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Image Registry | Docker Hub |
| Cloud | Microsoft Azure |
| Operating System | Ubuntu 24.04 |
| Monitoring | Prometheus, Grafana |
| Exporters | Node Exporter, cAdvisor |
| Version Control | Git, GitHub |

## Project Deployment Architecture

The application is deployed on an Azure Ubuntu Virtual Machine.

**Azure Infrastructure:**
- Resource Group: `task-tracker-api`
- Virtual Machine: `vm-task-tracker-dev`
- Region: Central India
- Operating System: Ubuntu Server 24.04 LTS
- Container Runtime: Docker
- Container Management: Docker Compose

## Application Access

Replace `PUBLIC_IP` with the current public IP address of the Azure VM.

| Service | Port | URL |
|---|---:|---|
| Frontend | 8081 | http://PUBLIC_IP:8081 |
| FastAPI Backend | 8000 | http://PUBLIC_IP:8000 |
| Swagger UI | 8000 | http://PUBLIC_IP:8000/docs |
| Health Check | 8000 | http://PUBLIC_IP:8000/health |
| Grafana | 3000 | http://PUBLIC_IP:3000 |
| Prometheus | 9090 | http://PUBLIC_IP:9090 |
| SSH | 22 | Azure VM SSH connection |
| PostgreSQL | 5432 | Internal Docker network |

Note: Monitoring dashboard access depends on the corresponding Docker port mappings and Azure Network Security Group rules. PostgreSQL is intended to remain accessible internally rather than publicly.

## Running the Project Locally

### Prerequisites

- Python 3.12+
- Docker Desktop
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Task-tracker-API
```

### 2. Configure Environment Variables

Create the required environment files based on the project's configuration.

Example:

```env
DATABASE_URL=postgresql://<username>:<password>@db:5432/task_tracker
SECRET_KEY=<your-secret-key>
```

Use the actual variable names and settings required by the application. Never commit production secrets to GitHub.

### 3. Build and Start Containers

```bash
docker compose up -d --build
```

### 4. Check Running Containers

```bash
docker compose ps
```

### 5. View Application Logs

```bash
docker compose logs -f web
```

### 6. Access the Application

Open the following URLs according to the configured local port mappings:

- Frontend: `http://localhost:8081`
- Backend: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`

### 7. Stop Containers

```bash
docker compose down
```

To stop containers without removing persistent database volumes:

```bash
docker compose down
```

Avoid using `docker compose down -v` unless you intentionally want to remove the associated volumes and database data.

## CI/CD Workflow

GitHub Actions is used to automate the application build and image publishing workflow.

**Workflow:**

1. Developer pushes code changes to GitHub.
2. GitHub Actions workflow is triggered.
3. Configured validation and build steps execute.
4. Docker image is built.
5. Application image is pushed to Docker Hub.
6. The updated image is used in the Azure deployment workflow.

This reduces manual build and release work and provides a repeatable application delivery process.

## Azure Deployment

The application is hosted on an Ubuntu virtual machine in Microsoft Azure.

To connect to the VM:

```bash
ssh -i <PRIVATE_KEY_PATH> azureuser@<PUBLIC_IP>
```

Navigate to the application directory:

```bash
cd ~/task-tracker-api
```

Check services:

```bash
docker compose ps
```

Pull updated images when using the image-based deployment configuration:

```bash
docker compose pull
docker compose up -d
```

Check application logs:

```bash
docker compose logs -f web
```

## Monitoring Setup

Monitoring is implemented using Prometheus and Grafana.

**Prometheus**
- Collects metrics from configured exporters.
- Stores time-series monitoring data.
- Provides PromQL for querying metrics.

**Node Exporter**
- Collects Linux host-level metrics.
- CPU utilization.
- Memory usage.
- Disk utilization.
- System uptime.

**cAdvisor**
- Collects Docker container-level metrics.
- Container CPU usage.
- Container memory consumption.
- Container resource utilization.

**Grafana**
- Uses Prometheus as a data source.
- Displays infrastructure and container metrics.
- Provides dashboards for monitoring system health.

## Useful Docker Commands

Check running containers:

```bash
docker ps
```

View all containers:

```bash
docker ps -a
```

View Docker images:

```bash
docker images
```

View resource utilization:

```bash
docker stats
```

View Docker Compose services:

```bash
docker compose ps
```

View service logs:

```bash
docker compose logs -f
```

Restart services:

```bash
docker compose restart
```

## Security Considerations

- Passwords are stored as hashes.
- JWT authentication protects private API endpoints.
- Environment variables are used for sensitive configuration.
- PostgreSQL should not be exposed directly to the public internet.
- SSH access should be restricted to trusted IP addresses.
- Monitoring dashboards should be protected with authentication and network restrictions.
- Production secrets should never be committed to source control.

## Learning Outcomes

Through this project, I gained hands-on experience in:

- Developing REST APIs using Python and FastAPI.
- Implementing JWT authentication and authorization.
- Managing PostgreSQL databases using SQLAlchemy and Alembic.
- Writing automated tests using Pytest.
- Containerizing applications using Docker.
- Managing multiple services using Docker Compose.
- Implementing CI/CD using GitHub Actions.
- Publishing Docker images to Docker Hub.
- Deploying applications on Microsoft Azure.
- Managing Ubuntu Linux servers.
- Monitoring infrastructure using Prometheus and Grafana.

## Author

**Lovepreet Singh**

