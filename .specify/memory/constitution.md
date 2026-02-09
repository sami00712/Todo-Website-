<!--
Sync Impact Report:
- Version change: 1.0.0 → 1.0.0 (initial constitution for Phase II)
- Modified principles: All principles added as new content
- Added sections: Core Principles, Additional Constraints, Development Workflow, Governance
- Removed sections: None (new file)
- Templates requiring updates: N/A (new constitution)
- Follow-up TODOs: None
-->

# Phase II – Todo Full-Stack Web Application Constitution

## Core Principles

### I. Strict Spec-Driven Development
All development must follow the Spec-Kit Plus workflow: Specification → Planning → Task Breakdown → Implementation. No code shall be written without corresponding specifications. This ensures alignment between business requirements and technical implementation.

### II. Agentic Dev Stack Workflow
Development must strictly follow the Claude Code and Spec-Kit Plus agentic workflow. All code generation must be performed by Claude Code agents following the Agentic Dev Stack: Specification → Planning → Task Breakdown → Implementation. Manual coding is prohibited.

### III. Security-First Design (NON-NEGOTIABLE)
All features must be designed with security as the primary concern. Authentication and authorization must be implemented at every layer. No feature shall be considered complete without proper security controls. All API endpoints must require JWT authentication.

### IV. Clean Architecture and Separation of Concerns
The application must maintain clear separation between frontend, backend, and database layers. Business logic must be isolated from infrastructure concerns. Dependencies must flow inward toward business rules, never outward.

### V. Multi-User Data Isolation
Every data operation must enforce user ownership. No user shall be able to access another user's data. Database queries must always be scoped by user_id. Backend must verify JWT tokens and enforce task ownership on every operation.

### VI. Production-Ready Code Quality
All code must meet production standards from the first commit. This includes proper error handling, logging, monitoring readiness, performance considerations, and maintainable architecture. No "temporary" or "quick" solutions allowed.

## Additional Constraints

### Technology Stack Requirements
- Frontend: Next.js 16+ with App Router
- Backend: FastAPI framework
- Authentication: Better Auth for frontend, JWT for backend verification
- Database: Neon Serverless PostgreSQL with SQLModel ORM
- No direct database access from frontend
- No file-based or in-memory persistence
- No hardcoded secrets

### Architecture Standards
- Monorepo structure with separate frontend and backend directories
- RESTful API design with consistent request/response schemas
- JWT-based authentication with shared secret verification
- Responsive user interface design
- Proper indexing for user-based queries
- All API requests must include Authorization: Bearer <token>

## Development Workflow

### Implementation Process
- All code must be generated via Claude Code agents
- No manual coding or edits permitted
- Follow the Agentic Dev Stack workflow strictly
- Specifications must be complete before implementation begins
- Each feature must have corresponding tests before completion
- Code review required for all changes

### Quality Gates
- All endpoints must be protected (401 Unauthorized without token)
- User-scoped database queries mandatory
- Frontend must attach JWT tokens to all requests
- Clear separation between UI and API logic required
- Authentication flows must be implemented for signup and signin
- All changes must pass through Spec-Kit managed specifications

## Governance

This constitution governs all development activities for the Todo Full-Stack Web Application Phase II. All team members must adhere to these principles and practices. Amendments to this constitution require explicit approval and documentation of the changes and their impact on existing work.

All pull requests and code reviews must verify compliance with these principles. Any deviation must be justified and approved through the proper channels. The constitution supersedes all other development practices and guidelines.

**Version**: 1.0.0 | **Ratified**: 2026-01-06 | **Last Amended**: 2026-01-06
