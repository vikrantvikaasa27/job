# Job Description Matching Platform

## Overview

This is a Flask web application that helps users match resumes to job descriptions. The platform allows users to upload job descriptions and resumes, then automatically matches them based on content analysis. Users can manage multiple job descriptions and track which resumes best match each position.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Framework
- **Flask**: Main web framework with SQLAlchemy ORM for database operations
- **Database**: SQLite by default with configurable DATABASE_URL for production databases
- **Authentication**: Flask-Login with secure password hashing using Werkzeug
- **Session Management**: Server-side sessions with configurable secret key

### Database Design
The application uses a relational database with four main entities:
- **Users**: Stores user accounts with authentication credentials
- **JobDescription**: Stores job postings linked to users
- **Resume**: Stores uploaded resume files and metadata
- **Match**: Links resumes to job descriptions (referenced but not fully implemented)

Key design decisions:
- Cascade deletes ensure data consistency when users or jobs are removed
- Separate content storage for resume text extraction
- Timestamped records for audit trails

### Frontend Architecture
- **Templates**: Jinja2 templating with Bootstrap 5 for responsive design
- **Static Assets**: Enhanced custom CSS with advanced CSS variables, gradients, and animations
- **JavaScript**: Vanilla JS with Feather Icons, ripple effects, and interactive animations
- **File Upload**: Enhanced drag-and-drop functionality with visual feedback and animations
- **UI Enhancements**: Modern glassmorphism effects, smooth transitions, hover animations, and interactive elements

### Security Features
- Password hashing with Werkzeug security utilities
- File upload restrictions (PDF, DOC, DOCX, TXT only)
- Size limits (16MB maximum)
- Secure filename handling
- Session-based authentication with login requirements

### Application Structure
- **Modular Design**: Separated concerns with dedicated files for routes, models, and configuration
- **Configuration Management**: Environment-based settings for database and secrets
- **Logging**: Debug-level logging for development and troubleshooting
- **Proxy Support**: ProxyFix middleware for deployment behind reverse proxies

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web framework and core functionality
- **Flask-SQLAlchemy**: Database ORM and connection management
- **Flask-Login**: User session and authentication management

### Frontend Libraries
- **Bootstrap 5**: CSS framework via CDN for responsive design
- **Feather Icons**: Icon library via CDN for consistent UI elements

### File Processing
- **Werkzeug**: Secure file upload handling and utilities
- File upload storage in local `uploads` directory

### Database
- **SQLite**: Default local database (configurable via DATABASE_URL)
- Connection pooling and ping testing for reliability

### Development Tools
- **Python Logging**: Built-in logging for debugging and monitoring
- Hot reload enabled for development environment