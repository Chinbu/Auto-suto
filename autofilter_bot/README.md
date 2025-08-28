# Telegram Auto-Filter Bot

This is a full-featured Telegram Auto-Filter Bot with a web admin panel, built with Python, Aiogram, and FastAPI.

## Core Features

- **File Management**: Admins can add files to the bot. The bot asks for rights confirmation before making files available.
- **User Search**: Users can search for files using natural language queries.
- **TMDB Integration**: Search is enhanced with TMDB, showing movie/series posters and details before providing file links.
- **Force Subscribe**: Users must join a specified channel before they can search for or receive files.
- **Two-Stage Shortener Verification**: A customizable two-stage verification flow using two different link shorteners to control file access.
- **Premium Plans**: Admins can create premium plans. Premium users bypass all verification steps.
- **Manual Payment Approval**: A complete flow for users to submit payment screenshots, which admins can approve or reject from a private channel.
- **Web Admin Panel**: A secure, login-protected web dashboard to view bot statistics.
- **Broadcast**: Admins can broadcast messages to all users of the bot.
- **Asynchronous**: Built with `asyncio`, `aiogram`, and `FastAPI` for high performance.
- **Deployable**: Ready to deploy on Heroku and Koyeb with `Procfile` and `Dockerfile`.

## Project Structure

```
/autofilter_bot/
├── bot/
│   ├── db/
│   │   ├── models.py         # SQLAlchemy ORM models
│   │   ├── requests.py       # Database query functions
│   │   └── database.py       # Database engine and session setup
│   ├── handlers/             # Aiogram handlers for bot commands
│   ├── middlewares/          # Aiogram middlewares (DB session, Force Subscribe)
│   ├── scheduler.py          # Background task for premium expiry
│   ├── states.py             # FSM states
│   ├── main.py               # Main entry point for the Telegram bot
│   └── ...
├── web/
│   ├── routers/              # FastAPI routers (auth, etc.)
│   ├── templates/            # Jinja2 HTML templates
│   ├── auth.py               # Authentication logic (JWT)
│   ├── dependencies.py       # FastAPI dependencies
│   └── main.py               # Main entry point for the web admin panel
├── migrations/               # Alembic database migrations
├── .env.example              # Example environment variables
├── requirements.txt          # Python dependencies
├── Procfile                  # For Heroku deployment
└── Dockerfile                # For Koyeb deployment
```

## Local Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd autofilter_bot
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate
    ```
3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Set up the database:**
    -   Make sure you have a PostgreSQL server running.
    -   Create a new database.
    -   Copy `.env.example` to `.env` and fill in your details, especially `DATABASE_URL` and `BOT_TOKEN`.
    -   Apply the database migrations:
        ```bash
        alembic upgrade head
        ```
5.  **Run the application:**
    -   To run the bot worker:
        ```bash
        python -m bot.main
        ```
    -   To run the web server:
        ```bash
        uvicorn web.main:app --reload
        ```

---

## Deployment Instructions

### Heroku

1.  **Create a Heroku App:** Create a new app from your Heroku dashboard.
2.  **Provision Add-ons:**
    -   In the "Resources" tab, search for `Heroku Postgres` and provision a free-tier database.
    -   Search for `Heroku Data for Redis` and provision a free-tier Redis instance.
3.  **Set Config Vars:**
    -   Heroku will automatically set `DATABASE_URL` and `REDIS_URL` from the add-ons.
    -   Go to the "Settings" tab and click "Reveal Config Vars".
    -   Add all other required variables from `.env.example` (e.g., `BOT_TOKEN`, `OWNER_ID`, `ADMIN_CHANNEL_ID`, `WEB_ADMIN_USERNAME`, `WEB_ADMIN_PASSWORD`, etc.).
4.  **Deploy:**
    -   Connect your GitHub repository in the "Deploy" tab and enable automatic deploys from your main branch.
    -   Alternatively, use the Heroku CLI to push your code.
5.  **Run Migrations:**
    -   After the first deployment, you need to run the database migrations.
    -   Go to the "More" button in the top right and select "Run console".
    -   Type `alembic upgrade head` and click "Run".
6.  **Scale Dynos:**
    -   In the "Resources" tab, ensure your `web` and `worker` dynos defined in the `Procfile` are turned on. You should have one of each.

### Koyeb

Koyeb is a great platform for this kind of application as it allows you to run multiple services from one repository easily.

1.  **Create Database and Redis:**
    -   In the Koyeb dashboard, create a new PostgreSQL database. Note the connection string.
    -   Create a new Redis database. Note the connection string.
2.  **Create the App:**
    -   Create a new App in Koyeb.
3.  **Create the Web Service:**
    -   Inside your App, create a new Service.
    -   Choose "Git" as the deployment method and select your repository.
    -   Koyeb will detect the `Dockerfile`.
    -   Under "Environment variables", add all the required variables from `.env.example`. Use the connection strings from the databases you created.
    -   Under "Run command", you can leave it blank to use the `CMD` from the `Dockerfile` (`gunicorn ...`).
    -   Deploy the service.
4.  **Create the Bot Worker Service:**
    -   Inside the same App, create another new Service.
    -   Select the same Git repository.
    -   Under "Environment variables", add the same variables again.
    -   **Crucially**, under "Run command", override the default command with: `python -m bot.main`
    -   Deploy the service.
5.  **Run Migrations:**
    -   You can run migrations by temporarily changing the run command of your `web` service to `alembic upgrade head`, deploying it, and then changing it back. Or you can run it from a one-off job if Koyeb supports it, or by SSHing into the running instance.

Your bot and web admin panel should now be running successfully on your chosen platform.
