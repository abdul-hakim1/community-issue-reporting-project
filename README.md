# Community Issue Reporting System

A professional web-based municipal issue reporting platform built with Flask, Bootstrap, and MySQL. Citizens can report local problems, administrators can manage and assign reports, and department officers can update field progress.

## System Overview

The system supports three user groups:

- Citizens submit issues, upload evidence, track status changes, receive notifications, and maintain profiles.
- Administrators manage users, categories, departments, assignments, issue states, analytics, and invalid reports.
- Department officers view assigned issues, add progress comments, and mark work as resolved.

## Problem Statement

Many communities rely on informal channels for reporting road damage, garbage, water, electricity, security, street lighting, and environmental problems. This causes duplicate reports, poor accountability, slow responses, and weak visibility for citizens and municipal leaders.

## Objectives

- Provide a secure portal for citizens to submit and track issues.
- Give administrators a dashboard for triage, assignment, and analytics.
- Enable departments to update progress from one accountable workflow.
- Maintain normalized, auditable data with status history and notifications.
- Offer a responsive interface suitable for desktop and mobile use.

## Technology Stack

- Frontend: HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js
- Backend: Python Flask with Blueprints
- Database: MySQL
- Version Control: Git

## Functional Requirements

- Authentication and role-based authorization
- Citizen, admin, and department dashboards
- CRUD operations for users, issues, categories, and departments
- Secure image upload
- Search and filtering
- Assignment workflow
- Status tracking and history
- Notification creation and reading
- Reports and dashboard analytics

## Non-Functional Requirements

- Security: password hashing, CSRF protection, role checks, file validation
- Scalability: modular blueprint structure and normalized schema
- Reliability: validation, exception handling, transactional database updates
- Performance: indexed relational tables and paginated views-ready structure
- Responsive design: Bootstrap layout, adaptive sidebar and cards
- Maintainability: service-style helpers, app factory, clean templates

## System Architecture

```text
Browser
  |
  | HTML/CSS/JS, Bootstrap
  v
Flask Application Factory
  |
  +-- auth blueprint
  +-- citizen blueprint
  +-- admin blueprint
  +-- department blueprint
  +-- api blueprint
  |
  +-- MySQL connection layer
  +-- upload validation
  +-- role authorization helpers
  v
MySQL Database
```

## Use Case Diagram

```mermaid
flowchart LR
  Citizen((Citizen))
  Admin((Administrator))
  Officer((Department Officer))
  Auth[Register / Login]
  Report[Submit Issue]
  Track[Track Status]
  Notify[View Notifications]
  ManageUsers[Manage Users]
  ManageIssues[Manage Issues]
  Assign[Assign Issue]
  Analytics[Generate Analytics]
  Assigned[View Assigned Issues]
  Progress[Update Progress]
  Resolve[Mark Resolved]

  Citizen --> Auth
  Citizen --> Report
  Citizen --> Track
  Citizen --> Notify
  Admin --> Auth
  Admin --> ManageUsers
  Admin --> ManageIssues
  Admin --> Assign
  Admin --> Analytics
  Officer --> Auth
  Officer --> Assigned
  Officer --> Progress
  Officer --> Resolve
```

## ER Diagram

```mermaid
erDiagram
  USERS ||--o{ ISSUES : reports
  USERS ||--o{ COMMENTS : writes
  USERS ||--o{ NOTIFICATIONS : receives
  USERS ||--o{ ISSUE_STATUS_HISTORY : changes
  CATEGORIES ||--o{ ISSUES : classifies
  DEPARTMENTS ||--o{ ISSUE_ASSIGNMENTS : receives
  ISSUES ||--o{ ISSUE_ASSIGNMENTS : assigned
  ISSUES ||--o{ COMMENTS : has
  ISSUES ||--o{ NOTIFICATIONS : triggers
  ISSUES ||--o{ ISSUE_STATUS_HISTORY : records

  USERS {
    int id PK
    varchar full_name
    varchar email UK
    varchar password_hash
    enum role
    varchar phone
    varchar address
    tinyint is_active
  }
```

## DFD Level 0

```mermaid
flowchart LR
  C[Citizen] -->|Issue details and image| S[Community Issue Reporting System]
  A[Administrator] -->|Assignments and updates| S
  D[Department Officer] -->|Progress and resolution| S
  S -->|Status and notifications| C
  S -->|Reports and analytics| A
  S -->|Assigned work| D
  S <-->|Users, issues, assignments, comments| DB[(MySQL Database)]
```

## DFD Level 1

```mermaid
flowchart TD
  Login[Authentication] --> Users[(users)]
  Submit[Issue Submission] --> Issues[(issues)]
  Submit --> Categories[(categories)]
  Assign[Assignment Management] --> Assignments[(issue_assignments)]
  Assign --> Departments[(departments)]
  Progress[Progress Updates] --> Comments[(comments)]
  Progress --> History[(issue_status_history)]
  Notify[Notification Service] --> Notifications[(notifications)]
  Analytics[Reports and Analytics] --> Issues
```

## Professional Folder Structure

```text
community_issue_reporting/
  app/
    __init__.py
    config.py
    db.py
    forms.py
    auth/
    citizen/
    admin/
    department/
    api/
    static/
    templates/
  database/
    schema.sql
    seed.sql
  docs/
    deployment.md
    testing.md
    user_manual.md
    future_improvements.md
  tests/
  run.py
  requirements.txt
  .env.example
```

## Quick Start

1. Create a virtual environment and install dependencies.
2. Create a MySQL database.
3. Run `database/schema.sql` and `database/seed.sql`.
4. Copy `.env.example` to `.env` and update credentials.
5. Run `python run.py`.

Seeded demo accounts are included in `database/seed.sql`:

- Admin: `admin@city.gov` / `Admin@12345`
- Officer: `roads@city.gov` / `Officer@12345`
- Citizen: `citizen@example.com` / `Citizen@12345`

For production, regenerate their password hashes with `tools/hash_password.py` and rotate the passwords before launch.

## Git

Initialize version control with:

```bash
git init
git add .
git commit -m "Initial community issue reporting system"
```
