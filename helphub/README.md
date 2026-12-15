# HelpHub

## Neighbourhood Help Exchange

HelpHub is a community-based web application that connects people who need assistance with nearby volunteers who are willing to help.

The platform allows users to create help requests for small neighbourhood needs such as grocery collection, medicine assistance, elderly support, and other local activities. Volunteers can view available requests, accept them, and complete the tasks.

---

# Features

## User Features

- User registration and login
- Secure password authentication
- Create help requests
- View personal help requests
- Track request status
- Edit profile information
- Cancel pending requests

## Volunteer Features

- View available help requests
- Search requests by category, location, or title
- Accept help requests
- Complete assigned requests
- Manage request workflow

---

# Request Workflow

## Deploying to Vercel

1. Import this GitHub repository into Vercel and set the project root directory to `helphub`.
2. Add `SECRET_KEY` and `DATABASE_URL` as Vercel environment variables for the deployments you use. Generate a strong session key with `python3 -c "import secrets; print(secrets.token_hex(32))"`.
3. Use a PostgreSQL database for `DATABASE_URL` and run `schema.sql` against it before using registration, login, or other database-backed features.
4. Deploy the project. Static assets are served from `public/static` at `/static`.

Do not commit production secrets to this repository. The app requires these environment variables on Vercel rather than falling back to local development settings.
