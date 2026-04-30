# Insighta CLI

A globally installable CLI tool for interacting with the Insighta Labs+ platform.

## Installation

```bash
pip install -e .
```

## Configuration

Create a `.env` file in the project root:

```env
BACKEND_URL=https://emedev-hng0.vercel.app
```

## Usage

### Authentication

```bash
# Login via GitHub OAuth
insighta login

# Check current user
insighta whoami

# Logout
insighta logout
```

### Profiles

```bash
# List all profiles
insighta profiles list

# Filter by gender
insighta profiles list --gender male

# Filter by country and age group
insighta profiles list --country NG --age-group adult

# Filter by age range
insighta profiles list --min-age 25 --max-age 40

# Sort results
insighta profiles list --sort-by age --order desc

# Paginate
insighta profiles list --page 2 --limit 20

# Get profile by ID
insighta profiles get <id>

# Natural language search
insighta profiles search "young males from nigeria"

# Create profile (admin only)
insighta profiles create --name "Harriet Tubman"

# Export to CSV
insighta profiles export --format csv

# Export with filters
insighta profiles export --format csv --gender male --country NG
```

## Token Handling

- Tokens are stored at `~/.insighta/credentials.json`
- Access token expires in 3 minutes
- Refresh token expires in 5 minutes
- CLI automatically refreshes expired access tokens using the refresh token
- If refresh token is expired, user is prompted to login again

## Authentication Flow

1. Run `insighta login`
2. CLI generates PKCE `code_verifier` and `code_challenge`
3. CLI starts a temporary local server on `localhost:8080`
4. Browser opens GitHub OAuth page
5. User authorizes the app
6. GitHub redirects to `localhost:8080/callback`
7. CLI captures `code` and `state`
8. CLI sends `code`, `state`, and `code_verifier` to backend
9. Backend verifies PKCE, exchanges code with GitHub, issues tokens
10. Tokens saved to `~/.insighta/credentials.json`
11. Terminal prints `Logged in as @username`

## Role Enforcement

- `analyst` — can list, search, and export profiles
- `admin` — can also create and delete profiles
- Role is enforced on the backend. CLI surfaces 403 errors clearly.