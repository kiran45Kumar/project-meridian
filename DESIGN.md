# Design Document

## Overview

Project Meridian is a backend wallet service built using Django REST Framework. The system allows users to create wallets, credit and debit balances, purchase items, claim rewards, and maintain a complete transaction history.

The design focuses on:

* Data consistency
* Transaction safety
* Concurrency handling
* Clean architecture
* Easy maintainability

---

# Architecture

The project follows a layered architecture.

```
Client
   │
   ▼
Views (API Layer)
   │
   ▼
Serializers (Validation)
   │
   ▼
Service Layer (Business Logic)
   │
   ▼
Models (Database)
   │
   ▼
PostgreSQL
```

### Responsibilities

Views

* Receive HTTP requests
* Validate request data using serializers
* Return HTTP responses

Serializers

* Validate incoming data
* Convert JSON into Python objects

Service Layer

* Contains all business logic
* Handles wallet operations
* Manages transactions
* Prevents business logic from being scattered across views

Models

* Represent database tables
* Define relationships between entities

---

# Database Design

The application consists of five main tables.

## Wallet

Stores each user's wallet balance.

Fields:

* id
* user
* balance
* created_at
* updated_at
* is_deleted

---

## Transaction

Stores every wallet transaction.

Fields:

* wallet
* transaction_type
* amount
* description
* created_at

Each credit, debit, purchase, or reward creates a transaction record.

---

## Inventory

Stores purchased items for each wallet.

Fields:

* wallet
* item_name
* quantity
* created_at

---

## RewardClaim

Tracks claimed rewards.

Fields:

* wallet
* reward_code
* claimed_at

A wallet cannot claim the same reward twice.

---

## IdempotencyKey

Stores processed request keys.

Fields:

* key
* response
* status_code
* created_at

This prevents duplicate processing if the same request is sent multiple times.

---

# Concurrency Handling

Multiple requests may try to update the same wallet simultaneously.

To prevent race conditions, the project uses:

## transaction.atomic

Ensures that all database operations succeed together.

If any operation fails, the complete transaction is rolled back.

---

## select_for_update()

Locks the wallet row while a transaction is executing.

This prevents two requests from modifying the wallet balance at the same time.

---

# Validation

Validation is handled using Django REST Framework serializers.

Examples include:

* Positive amounts only
* Required fields
* Duplicate reward prevention
* Sufficient wallet balance
* Existing wallet validation

---

# Idempotency

Credit and purchase APIs support idempotency.

Clients send an `Idempotency-Key` header.

If the same key is received again:

* The previous response is returned.
* No duplicate transaction is created.

This protects against retries caused by network failures.


# API Design Principles

The project follows RESTful conventions.

* Resources use meaningful URLs.
* Proper HTTP methods are used.
* Appropriate HTTP status codes are returned.
* Validation errors return descriptive messages.

---

# Future Improvements

* JWT Authentication
* Redis caching
* Background processing with Celery
* Rate limiting
* Pagination
* Search and filtering
* Audit logging
* Event-driven architecture
