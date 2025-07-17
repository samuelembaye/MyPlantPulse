# PlantPulse Backend - Docker Setup

This is the backend API for PlantPulse, a plant care management application with AI-powered features.

## Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed
- A Gemini API key from Google

### Environment Setup

1. Create a `.env` file in the backend directory:
```bash
DATABASE_URL=postgresql://testuser:testpassword@db:5432/plantpulse_db
ACCESS_TOKEN_EXPIRE_MINUTES=30
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### Running the Application

1. Start the services:
```bash
docker-compose up --build
```

2. The API will be available at `http://localhost:8000`

3. PostgreSQL database will be available at `localhost:5433`

### API Documentation

Once running, visit:
- API docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### Demo Data (Optional)

To seed the database with sample plants and users:

```bash
# After the containers are running
docker-compose exec api python seed_plants.py
```

This creates:
- Demo users: `demo@plantpulse.com` / `demopassword`
- Sample plants with various care levels

### API Endpoints

#### Authentication
- `POST /v1/api/user` - Register user
- `POST /v1/api/token` - Login
- `DELETE /v1/api/logout` - Logout

#### Plant Management
- `GET /v1/api/plants` - Get user's plants
- `POST /v1/api/plants` - Add new plant
- `GET /v1/api/plants/{id}` - Get plant details
- `PUT /v1/api/plants/{id}` - Update plant
- `DELETE /v1/api/plants/{id}` - Remove plant
- `POST /v1/api/plants/{id}/water` - Record watering

#### AI Features (Requires Gemini API Key)
- `POST /v1/ai/plant-care-advice/{id}` - Get care advice
- `POST /v1/ai/plant-identification` - Identify plant from description
- `POST /v1/ai/plant-health-check/{id}` - Diagnose health issues
- `POST /v1/ai/watering-reminder/{id}` - Get watering reminders

### Development

To run in development mode with live reload:

```bash
# Edit docker-compose.yml to add volume mount
volumes:
  - .:/app
  
# Then restart
docker-compose up --build
```

### Database Management

View database:
```bash
docker-compose exec db psql -U testuser -d plantpulse_db
```

Reset database:
```bash
docker-compose down -v
docker-compose up --build
```

### Troubleshooting

1. **Port conflicts**: Change ports in `docker-compose.yml` if 8000 or 5433 are in use
2. **Database connection issues**: Ensure the database service is healthy before the API starts
3. **Gemini API errors**: Verify your API key is correct and has proper permissions

### Production Deployment

For production:
1. Use environment-specific `.env` files
2. Set strong database passwords
3. Configure proper CORS origins in `main.py`
4. Use a reverse proxy (nginx) for HTTPS
5. Set up proper logging and monitoring 