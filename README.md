*This project has been created as part of the 42 curriculum by <login1>, <login2>, <login3>, <login4>[, <login5>].*

# Miftah CRM — `ft_transcendence`

## Description

**Miftah CRM** is a full-stack web application designed for vehicle rental and fleet management. It enables teams to manage clients, employees, vehicles, reservations, and company roles securely in a multi-user environment, backed by production-style DevOps observability (ELK log management and Prometheus/Grafana monitoring).

### Key Features
- **Authentication & User Management:** Secure email/password login, CSRF protection, password reset flow, user profiles, and role-based employee management.
- **Fleet & Reservation Management:** Track vehicles, vehicle documents, clients, reservations, status changes, payments, and notes.
- **Multi-User & Role-Based Access:** Support for multiple concurrent users with company roles and permissions.
- **Global Search & Filtering:** Search, filtering, and pagination across core resources.
- **Observability Stack:**
  - Centralized logging with **Filebeat → Logstash (TLS) → Elasticsearch (HTTPS) → Kibana**, including automated ILM retention and SLM daily snapshot archiving.
  - Monitoring and alerting with **Blackbox Exporter → Prometheus → Grafana**, including provisioned dashboards and alerting rules.
- **Legal & Compliance Pages:** Accessible **Privacy Policy** and **Terms of Service** pages.

---

## Instructions

### Prerequisites
- **Docker** and **Docker Compose** (v2+)
- **GNU Make**
- **Git**
- **OpenSSL** (used by TLS generation scripts if certs are not yet generated)
- **Bash**

### Setup & Configuration
1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd ft_transcendence
   ```
2. Create your local environment file from the provided template:
   ```bash
   cp .env.example .env
   ```
3. Fill in all required values in `.env` (database credentials, Django secret key, `ELK_VERSION`, `ELASTIC_PASSWORD`, `KIBANA_PASSWORD`, `LOGSTASH_WRITER_PASSWORD`, Grafana admin credentials, log directory paths, etc.).
   > **Note:** Never commit `.env` or private TLS keys (`*.key`) to Git. They are excluded via `.gitignore`.

### Execution (Single Command)
Start the entire application and observability stack with a single command:
```bash
make
```
Behind the scenes, `Makefile` invokes `observability/scripts/deploy-with-logs.sh`, which:
1. Generates missing self-signed TLS certificates for Nginx and Logstash.
2. Starts the application stack (`nginx`, `frontend`, `backend`, `postgres`) and observability stack (`elasticsearch`, `logstash`, `kibana`, `filebeat`, `prometheus`, `blackbox`, `grafana`).
3. Waits for Elasticsearch to report `healthy`.
4. Configures the Elasticsearch CA for Logstash, creates the `logstash_writer` user, sets up the snapshot repository, applies SLM archive (`crm-logs-daily`) and ILM retention (`crm-logs-retention`) policies, and installs the `crm-logs-v2-template` index template.

### Useful Commands
- **Check container health:**
  ```bash
  docker ps --format "table {{.Names}}\t{{.Status}}"
  ```
- **Verify Elasticsearch indices:**
  ```bash
  docker exec ft_transcendence-elasticsearch-1 curl -sk -u "elastic:${ELASTIC_PASSWORD}" "https://localhost:9200/_cat/indices/crm-*?v"
  ```
- **Verify ILM retention policy (`crm-logs-retention`):**
  ```bash
  docker exec ft_transcendence-elasticsearch-1 curl -sk -u "elastic:${ELASTIC_PASSWORD}" "https://localhost:9200/_ilm/policy/crm-logs-retention?pretty"
  ```
- **Verify SLM archive policy (`crm-logs-daily`):**
  ```bash
  docker exec ft_transcendence-elasticsearch-1 curl -sk -u "elastic:${ELASTIC_PASSWORD}" "https://localhost:9200/_slm/policy?pretty"
  ```
- **Stop services:**
  ```bash
  make down
  ```
  *(Update this command if your `Makefile` uses a different target name.)*

---

## Resources

### Documentation & References
- [Docker & Docker Compose Documentation](https://docs.docker.com/compose/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Django & Django REST Framework Documentation](https://www.django-project.com/)
- [React & Vite Documentation](https://react.dev/)
- [Elasticsearch, Logstash, Kibana & Filebeat Documentation](https://www.elastic.co/guide/index.html)
- [Prometheus Documentation & Alerting Rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [Grafana Provisioning Documentation](https://grafana.com/docs/grafana/latest/administration/provisioning/)
- [Blackbox Exporter Documentation](https://github.com/prometheus/blackbox_exporter)

### AI Usage
In accordance with the 42 AI guidelines, AI tools were used transparently as a learning and review assistant:
- **DevOps Auditing & Debugging:** Reviewing Docker Compose structure, diagnosing relative bind-mount path conflicts (`observability/prometheus`), verifying ILM/SLM policies, and drafting Prometheus alerting rules (`alert_rules.yml`).
- **Documentation:** Structuring this `README.md` to ensure alignment with Chapter VI requirements.
- All code, configurations, and infrastructure changes were reviewed, tested, and understood by the team before inclusion.

---

## Team Information

| Login | Role(s) | Responsibilities |
| :--- | :--- | :--- |
| `<login1>` | Product Owner (PO) / Developer | Defines product vision, prioritizes backlog, validates features, communicates with evaluators. |
| `<login2>` | Project Manager (PM) / Scrum Master / Developer | Coordinates meetings, tracks deadlines, manages blockers, oversees team communication. |
| `<login3>` | Technical Lead / Architect / Developer | Defines technical architecture, stack decisions, code quality standards, and reviews critical PRs. |
| `<login4>` | Developer (DevOps / Observability) | Implements Docker orchestration, Nginx TLS, ELK stack, ILM/SLM policies, Prometheus, Grafana, and alerting. |
| `<login5>` | Developer | *(Remove this row if your team has 4 members.)* |

---

## Project Management

- **Work Organization:** Tasks were broken down into frontend, backend, and DevOps/observability workstreams and tracked via [GitHub Issues / Trello / Notion — specify yours].
- **Meetings & Syncs:** Regular [weekly / bi-weekly] team check-ins to review progress, resolve blockers, and validate module integration.
- **Communication Channels:** [Discord / Slack / WhatsApp — specify yours].
- **Version Control:** Feature branches with pull requests and peer code reviews before merging into `main`.

---

## Technical Stack

- **Frontend:** React (Vite), Tailwind CSS, Axios, reusable UI component library (`components/ui/`).
  - *Justification:* Fast development builds with Vite, modular feature-based structure, and responsive styling.
- **Backend:** Django (Python) with Django REST Framework.
  - *Justification:* Built-in ORM, migrations, authentication, security protections (CSRF, password hashing), and clean app separation (`users`, `company`, `clients`, `vehicles`, `reservations`, `core`).
- **Database:** PostgreSQL.
  - *Justification:* Reliable relational database with strong support for concurrent multi-user transactions and clear schema relations.
- **Reverse Proxy & Security:** Nginx with HTTPS/TLS termination.
- **Observability (Logging):** Filebeat, Logstash, Elasticsearch, Kibana (ELK Stack).
- **Observability (Metrics & Alerting):** Prometheus, Blackbox Exporter, Grafana.
- **Containerization:** Docker & Docker Compose orchestrated via `Makefile` and shell scripts.

---

## Database Schema

Below is a high-level overview of the core relational schema (managed via Django ORM migrations in `backend/ft_trans/apps/*/migrations/`):

- **`users` (`User`)**
  - Stores account credentials (hashed passwords), username, email, phone number, profile photo, and foreign key to role.
- **`company` (`Company` / `Role` / Settings)**
  - Stores company configuration, default roles, and permissions used to control access across modules.
- **`clients` (`Client`)**
  - Stores client profile data, email, national ID (`lacart`), passport, driver's license, and metadata.
- **`vehicles` (`Vehicle`, `VehicleDocument`)**
  - Stores fleet vehicle details and linked uploaded documents (`VehicleDocument` → `Vehicle`).
- **`reservations` (`Reservation`, `StatusChange`, `Note`)**
  - Links `Client` and `Vehicle` with rental dates, return date, payment method, status history (`StatusChange`), and notes (`Note`).

*(Tip: Consider adding a simple Mermaid ER diagram or PNG screenshot here before final evaluation.)*

---

## Features List

- **Authentication & Account Management** (`<login>`) — Login, logout, CSRF token flow, password reset request/confirm, and user profile management.
- **Employee & Role Management** (`<login>`) — Create/list employees, assign company roles, and enforce role-based permissions.
- **Client Management** (`<login>`) — Create, view, update, and filter client profiles.
- **Vehicle & Document Management** (`<login>`) — Track vehicles and associated documents with validation.
- **Reservation Lifecycle** (`<login>`) — Manage bookings, status transitions, payment methods, and notes.
- **Global Search & Filtering** (`<login>`) — Search and pagination across backend resources.
- **Centralized Logging (ELK)** (`<login4>`) — Collects Nginx and Django logs via Filebeat, transforms via Logstash over TLS, indexes into Elasticsearch with daily ILM retention and SLM snapshot archiving, and visualizes in Kibana.
- **Monitoring & Alerting (Prometheus + Grafana)** (`<login4>`) — Probes service availability, latency, and SSL certificate expiry using Blackbox Exporter; evaluates alert rules in Prometheus; visualizes health in Grafana.
- **Privacy Policy & Terms of Service** (`<login>`) — Accessible legal pages linked from the frontend.

---

## Modules

> **Note:** Adjust the non-DevOps rows below to match the exact modules your team claims so your total reaches at least **14 points**.

| Category | Module | Type | Points | Owner(s) |
| :--- | :--- | :---: | :---: | :--- |
| **Web** | Use a framework for both the frontend (React) and backend (Django) | Major | 2 | `<login1>`, `<login2>` |
| **Web** | Use an ORM for the database (Django ORM) | Minor | 1 | `<login2>` |
| **Web** | Advanced search functionality with filters, sorting, and pagination | Minor | 1 | `<login>` |
| **Web** | Custom-made design system with reusable components | Minor | 1 | `<login>` |
| **User Management** | Standard user management and authentication | Major | 2 | `<login>` |
| **User Management** | Advanced permissions system (roles & CRUD) | Major | 2 | `<login>` |
| **User Management** | Organization/Company management system | Major | 2 | `<login>` |
| **DevOps** | **Infrastructure for log management using ELK (Elasticsearch, Logstash, Kibana)** | Major | 2 | `<login4>` |
| **DevOps** | **Monitoring system with Prometheus and Grafana** | Major | 2 | `<login4>` |
| **Total** | | | **15** | *(Verify exact total before submission)* |

### DevOps Module Implementation Details
1. **ELK Log Management (Major — 2 pts):**
   - **Collection & Transformation:** `filebeat` ships Nginx and Django container logs to `logstash` (`observability/logstash/active/crm-beats.conf`) over TLS.
   - **Storage & Indexing:** Logs are indexed daily into `crm-logs-v2-YYYY.MM.DD` in `elasticsearch` over HTTPS using a dedicated `logstash_writer` account.
   - **Retention & Archiving:** `crm-logs-v2-template` automatically applies the `crm-logs-retention` ILM policy. The `crm-logs-daily` SLM policy snapshots `crm-logs-v2-*` daily at 02:00 UTC into `crm_logs_archive` with a 30-day retention window.
   - **Visualization & Security:** `kibana` connects to Elasticsearch with credentials from `.env` and includes a pre-built dashboard (`observability/kibana/crm-dashboard.ndjson`).
2. **Prometheus & Grafana Monitoring (Major — 2 pts):**
   - **Collection & Exporters:** `blackbox` probes HTTPS endpoints, latency, and SSL certificate expiry; `prometheus` scrapes targets defined in `observability/prometheus/prometheus.yml`.
   - **Alerting Rules:** Provisioned via `observability/prometheus/alert_rules.yml` (`ServiceDown`, `HighProbeLatency`, `SSLCertExpiringSoon`).
   - **Dashboards & Security:** `grafana` auto-provisions Prometheus as its datasource and loads `observability/grafana/dashboards/health-overview.json`, secured by credentials loaded from `.env`.

---

## Individual Contributions

- **`<login1>`:** *(List specific features/modules implemented, challenges faced, and how they were overcome.)*
- **`<login2>`:** *(List specific features/modules implemented, challenges faced, and how they were overcome.)*
- **`<login3>`:** *(List specific features/modules implemented, challenges faced, and how they were overcome.)*
- **`<login4>` (DevOps & Observability):**
  - Orchestrated the multi-file Docker Compose stack (`compose.yaml`, `compose.elk.yaml`, `compose.prometheus.yaml`, `compose.grafana.yaml`) behind a single `Makefile` command and `deploy-with-logs.sh`.
  - Set up automated TLS generation scripts for Nginx, Logstash, and Elasticsearch without committing private keys to Git.
  - Configured the Filebeat → Logstash → Elasticsearch → Kibana pipeline with `crm-logs-retention` (ILM), `crm-logs-daily` (SLM), and `crm-logs-v2-template`.
  - Configured Prometheus, Blackbox Exporter, Grafana dashboard provisioning, and provisioned alerting rules (`alert_rules.yml`).
  - *Challenges overcome:* Resolving Docker Compose relative bind-mount path conflicts across split Compose files, aligning TLS trust boundaries between services, and ensuring reproducible single-command startup.