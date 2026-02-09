# Todo AI Chatbot Feature Specification

## Overview
This document outlines the requirements for the AI-powered conversational todo chatbot (Phase III) of the Todo application.

## Architecture Requirements
- Stateless FastAPI backend
- Conversation state persisted in Neon PostgreSQL
- AI Agent uses MCP tools to manage todos
- MCP tools are stateless and store all state in the database
- Authentication via Better Auth with JWT verification

## Frontend Requirements
- ChatKit-based UI inside /frontend/src/components/ChatBot.tsx
- Integration with POST /api/{user_id}/chat endpoint
- JWT token sent with each request
- Display assistant responses and confirmations
- Resume conversations using conversation_id
- Follow existing frontend conventions

## Backend Requirements
- Extended FastAPI app in /backend/src/api/chat_router.py
- POST /api/{user_id}/chat endpoint
- OpenAI Agents SDK implementation (Agent + Runner)
- Fetch conversation history from database
- Persist user and assistant messages
- Return AI response and MCP tool calls
- JWT verification and user ownership enforcement

## MCP Server Requirements
- MCP server using Official MCP SDK
- Exposed tools:
  - add_task
  - list_tasks
  - complete_task
  - delete_task
  - update_task
- Tools must:
  - Accept user_id
  - Be stateless
  - Persist data via SQLModel + Neon PostgreSQL
  - Enforce task ownership

## Database Models
- SQLModel models for Conversation and Message
- Reuse Task model from Phase II
- Migration scripts if required

## Agent Behavior Requirements
- Map natural language intents to MCP tools
- Chain tools when required
- Confirm every action in natural language
- Gracefully handle errors (task not found, invalid input)
- Support task creation, listing, updating, completion, and deletion

## Conversation Flow
1. Receive user message
2. Load conversation history from DB
3. Store user message
4. Run agent with MCP tools
5. Execute MCP tool calls
6. Store assistant response
7. Return response + tool_calls
8. Maintain stateless server behavior

## Endpoints
- POST /api/v1/chat/{user_id} - Process chat messages
- GET /api/v1/chat/{user_id}/conversations/{conversation_id} - Get conversation history
- GET /api/v1/chat/{user_id}/conversations - List user conversations

## Security
- JWT token verification for all endpoints
- User ownership enforcement
- No access to other users' data