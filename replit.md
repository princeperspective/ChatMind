# AI ChatBot

## Overview

A web-based AI chatbot application built with Flask that provides an interactive conversational interface powered by OpenAI's GPT-4o model. The application features a clean, dark-themed UI with real-time messaging capabilities and session-based conversation history management.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Vanilla JavaScript with Bootstrap 5 for UI components
- **Theme**: Dark theme using Replit's Bootstrap agent theme
- **Real-time Communication**: AJAX-based messaging with JSON API endpoints
- **Session Management**: Client-side session handling with conversation persistence
- **Responsive Design**: Mobile-first approach with Bootstrap grid system

### Backend Architecture
- **Web Framework**: Flask (Python) with session-based user management
- **API Design**: RESTful endpoints for chat interactions (`/chat` POST endpoint)
- **Session Handling**: Flask sessions with UUID-based session identification
- **Conversation Storage**: In-memory storage using dictionary structure per session
- **Error Handling**: Comprehensive error handling with logging for debugging

### Data Storage
- **Primary Storage**: In-memory conversation store (dictionary-based)
- **Session Persistence**: Flask session cookies for user identification
- **Data Structure**: Session-based conversation arrays storing message history

### AI Integration
- **AI Provider**: OpenAI API integration using official Python client
- **Model**: GPT-4o (latest model as of May 2024)
- **Conversation Context**: Maintains full conversation history for context-aware responses
- **API Management**: Environment variable configuration for API keys

## External Dependencies

### Third-party Services
- **OpenAI API**: Core AI functionality for generating conversational responses
- **CDN Resources**: Bootstrap CSS, Font Awesome icons via CDN delivery

### Python Packages
- **Flask**: Web framework for server-side application logic
- **OpenAI**: Official OpenAI Python client for API interactions

### Frontend Libraries
- **Bootstrap 5**: UI framework with dark theme support
- **Font Awesome**: Icon library for enhanced user interface elements

### Environment Configuration
- **OPENAI_API_KEY**: Required environment variable for OpenAI API access
- **SESSION_SECRET**: Optional environment variable for Flask session security