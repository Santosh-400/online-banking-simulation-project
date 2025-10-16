# Online Banking Simulation Project

A full-stack simulation of an online banking system built with Flask, SQLAlchemy, and MySQL. This project demonstrates secure user authentication, account management, and transaction handling in a modular, extensible architecture.

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Environment Variables](#environment-variables)
- [Database Schema](#database-schema)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Contributing](#contributing)
- [License](#license)

---

## Features

- User registration and login (JWT authentication)
- Secure password hashing (bcrypt)
- Role-based access (user/admin)
- Account creation and management
- Transaction history (deposit, withdraw, transfer)
- Admin and user dashboards (HTML templates)
- Concurrency test script for robustness

## Tech Stack

- Python 3.10+
- Flask 3.0.3
- SQLAlchemy 2.0.34
- PyMySQL 1.1.1
- bcrypt, python-dotenv, Flask-JWT-Extended
- MySQL (local or remote)

## Project Structure

```
online-banking-sim/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   ├── auth.py
│   ├── accounts.py
│   ├── routes.py
│   ├── roles.py
│   ├── manage.py
│   ├── webapp.py
│   ├── scripts/
│   │   └── concurrency_test.py
│   └── templates/
│       ├── index.html
│       ├── login.html
│       ├── user_dashboard.html
│       └── admin_dashboard.html
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup Instructions

1. **Clone the repository**
	 ```bash
	 git clone https://github.com/Santosh-400/online-banking-simulation-project.git
	 cd online-banking-simulation-project
	 ```

2. **Create and activate a virtual environment**
	 ```bash
	 python -m venv .venv
	 .venv\Scripts\Activate.ps1   # On Windows PowerShell
	 ```

3. **Install dependencies**
	 ```bash
	 pip install -r requirements.txt
	 ```

4. **Configure environment variables**
	 - Copy `app/.env.example` to `app/.env` and update with your MySQL credentials:
		 ```
		 FLASK_ENV=development
		 JWT_SECRET_KEY=your-secret-key
		 DB_HOST=127.0.0.1
		 DB_PORT=3306
		 DB_NAME=bankdb
		 DB_USER=root
		 DB_PASS=yourpassword
		 ```

5. **Create the database and tables**
	 - Ensure MySQL is running and the user has privileges.
	 - Create the database:
		 ```bash
		 python -c "import pymysql; conn = pymysql.connect(host='127.0.0.1', user='root', password='yourpassword'); cursor = conn.cursor(); cursor.execute('CREATE DATABASE IF NOT EXISTS bankdb'); conn.close()"
		 ```
	 - Create tables:
		 ```bash
		 python -m app.manage createdb
		 ```

## Usage

- **Run the development server**
	```bash
	python -m flask --app app.main run --debug
	```
- Access the app at [http://127.0.0.1:5000](http://127.0.0.1:5000)

## API Endpoints

- `POST /auth/register` — Register a new user
- `POST /auth/login` — Login and receive JWT token
- `GET /health` — Health check
- Additional endpoints for account and transaction management

## Database Schema

- **User**: id, email, password_hash, password (plain, not secure), role, created_at
- **Account**: id, user_id, currency, balance, created_at
- **Transaction**: id, account_id, type, amount, balance_after, note, created_at

## Testing

- Run concurrency tests:
	```bash
	python app/scripts/concurrency_test.py
	```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/YourFeature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/YourFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

---