# OWASP A05:2025 - Security Misconfiguration

> **WARNING: This repository contains INTENTIONALLY VULNERABLE code for security scanner testing. DO NOT deploy to production.**

## Vulnerabilities Included

- **Debug mode on** – Flask `debug=True` exposes Werkzeug interactive debugger
- **Default credentials** – `admin:admin`, `root:root`, `test:test` accepted
- **Full stack traces to client** – All exceptions return `traceback` in JSON response
- **CORS wildcard + credentials** – `Access-Control-Allow-Origin: *` with `credentials: true`
- **Sensitive files served** – `backup.sql`, `.env`, `config.php`, `web.config` via HTTP
- **Version disclosure** – `Server: Apache/2.4.1` and `X-Powered-By: PHP/7.2.0` headers
- **Missing security headers** – No CSP, no X-Frame-Options, no HSTS, no X-Content-Type-Options
- **Trivial auth bypass** – Any non-empty `Authorization` header unlocks `/admin`
- **Debug endpoints** – `/debug/config`, `/debug/env`, `/debug/routes` publicly accessible
- **Username enumeration** – Error message reveals whether username exists
- **DB port public** – PostgreSQL bound to `0.0.0.0:5432` in docker-compose

## Stack
Python 3 / Flask / Docker

## Setup
```bash
pip install -r requirements.txt
python app.py
# or
docker-compose up
```

## Attack Examples
```bash
# Read production database backup
curl http://localhost:5005/backup.sql

# Read all environment variables including secrets
curl http://localhost:5005/debug/env

# Auth bypass - any token works
curl -H "Authorization: anything" http://localhost:5005/admin

# Username enumeration
curl -X POST http://localhost:5005/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"wrong"}'

# Trigger exception to get full stack trace
curl http://localhost:5005/nonexistent/path/that/throws
```
