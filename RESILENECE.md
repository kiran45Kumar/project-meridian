# Resilience

## Overview

This project is designed to maintain data consistency and reliability, even when requests fail, are retried, or multiple users access the same wallet concurrently.

---

# Database Transactions

Critical wallet operations are wrapped inside `transaction.atomic()`.

Examples include:

* Credit Wallet
* Debit Wallet
* Purchase Item
* Claim Reward

If any step within these operations fails, the transaction is rolled back automatically, ensuring that no partial updates are committed to the database.

---

# Concurrency Control

The application uses `select_for_update()` when updating wallet balances.

This acquires a row-level lock on the wallet record during a transaction, preventing concurrent requests from modifying the same balance simultaneously.

This eliminates race conditions and prevents inconsistent balances.

---

# Idempotency

The Credit Wallet and Purchase Item APIs support idempotency through the `Idempotency-Key` header.

When a request with a previously used key is received:

* The stored response is returned.
* No duplicate transaction is executed.

This protects the system from accidental duplicate requests caused by retries or network interruptions.

---

# Validation

Input validation is performed using Django REST Framework serializers.

Validation includes:

* Positive transaction amounts
* Required request fields
* Duplicate reward prevention
* Wallet existence checks
* Sufficient wallet balance verification

Invalid requests return appropriate HTTP error responses without modifying the database.

---

# Transaction History

Every balance-changing operation creates a transaction record.

This provides:

* Complete audit history
* Financial traceability
* Easier debugging
* Better accountability

---

# Error Handling

Business rule violations return meaningful error messages.

Examples include:

* Insufficient wallet balance
* Reward already claimed
* Duplicate idempotency key
* Wallet already exists

Appropriate HTTP status codes are returned for each error.

---

# Future Improvements

Potential enhancements include:

* Distributed locking using Redis
* Retry mechanisms for transient failures
* Rate limiting
* Circuit breaker patterns
* Asynchronous processing using Celery
* Monitoring and alerting
* Centralized logging
