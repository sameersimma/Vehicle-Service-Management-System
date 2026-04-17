# Vehicle Service Management System

A full-stack assignment project built with Django, React, SQLite, and Recharts.

## Features

- Register components and repair services with pricing
- Register vehicles and track repair intake details
- Add issues to a vehicle and choose either a new component or a repair service
- Calculate final repair cost with quantity and labor charges
- Simulate payment and mark jobs as paid
- View daily, monthly, and yearly revenue charts
- Run backend unit tests for core workflows

## Tech Stack

- Backend: Django
- Frontend: React + Vite
- Database: SQLite
- Charts: Recharts

## Project Structure

- `backend/` Django project and API
- `frontend/` React application
- `requirements.txt` Python dependencies

## Backend Setup

```bash
python -m pip install -r requirements.txt
python backend/manage.py migrate
python backend/manage.py runserver
```

Backend URL: `http://127.0.0.1:8000/`

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://127.0.0.1:5173/`

## API Endpoints

- `GET, POST /api/components/`
- `GET, POST /api/vehicles/`
- `GET, POST /api/issues/`
- `POST /api/vehicles/<id>/pay/`
- `GET /api/revenue/`

## Tests

```bash
python backend/manage.py test workshop
```
