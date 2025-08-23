# Overview

A decentralized warranty management system built on the Aptos blockchain. The system allows users to create, store, and manage product warranties securely on-chain while providing a REST API for easy integration. The application uses Flask for the web framework and implements JWT authentication for secure access to warranty data.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Framework
- **Flask REST API**: Serves as the main application framework with Flask-RESTful for structured endpoint handling
- **Modular Service Architecture**: Business logic separated into distinct services (WarrantyService, BlockchainService, CacheManager)
- **JWT Authentication**: Token-based authentication system for securing API endpoints

## Blockchain Integration
- **Aptos SDK Integration**: Direct connection to Aptos blockchain network using the official Python SDK
- **Smart Contract Interaction**: Handles warranty creation and storage on-chain through entry functions
- **Account Management**: Manages blockchain accounts and private keys for transaction signing
- **Transaction Management**: Configured gas limits and timeout settings for reliable blockchain operations

## Data Management
- **File-based Caching**: JSON file caching system for improved performance and offline capability
- **Warranty Data Models**: Structured data validation and serialization using custom model classes
- **Cache Expiration**: Time-based cache invalidation to ensure data freshness

## API Design
- **RESTful Endpoints**: Standardized HTTP methods and response formats
- **Health Check System**: Built-in service monitoring and blockchain connectivity verification
- **Error Handling**: Comprehensive exception handling with structured error responses
- **Rate Limiting**: Configurable request throttling for API protection

## Security Features
- **JWT Token Validation**: Secure user session management with configurable expiration
- **Input Validation**: Comprehensive data validation for warranty creation and updates
- **Environment-based Configuration**: Secure handling of sensitive credentials through environment variables

## Configuration Management
- **Environment-driven Config**: All settings configurable through environment variables
- **Development/Production Modes**: Separate configurations for different deployment environments
- **Blockchain Network Selection**: Configurable node URLs for different Aptos networks (devnet, testnet, mainnet)

# External Dependencies

## Blockchain Services
- **Aptos Network**: Primary blockchain for warranty storage and verification
- **Aptos SDK**: Python library for blockchain interaction and transaction management
- **Aptos CLI**: Command-line tools for contract deployment and account management

## Web Framework
- **Flask**: Core web application framework
- **Flask-RESTful**: REST API structure and resource management

## Authentication & Security
- **PyJWT**: JSON Web Token implementation for user authentication
- **Cryptographic Libraries**: Built into Aptos SDK for transaction signing and verification

## Development Tools
- **Python Standard Library**: JSON, datetime, logging, and file system operations
- **Environment Variables**: Configuration management without external dependency management tools

## Network Dependencies
- **HTTPS Endpoints**: Aptos node and faucet URLs for blockchain connectivity
- **REST Client**: Built-in HTTP client through Aptos SDK for blockchain communication