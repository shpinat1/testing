# SmartBot MVP Demo Guide

This guide walks you through the complete demo flow of the SmartBot MVP platform.

## 🚀 Quick Start

1. **Start the application**:
   ```bash
   make dev
   ```

2. **Access the application**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

3. **Seed demo data**:
   ```bash
   cd backend && python scripts/seed.py
   ```

## 📋 Demo Accounts

- **Employer**: `employer@demo.com` / `password123`
- **Admin**: `admin@demo.com` / `password123`

## 🎯 Demo Scenarios

### Scenario 1: Candidate Journey

1. **Register as Candidate**:
   - Go to http://localhost:5173/register
   - Create account with role "Employer" (for demo purposes)
   - Login with your credentials

2. **Create Candidate Profile**:
   - Navigate to http://localhost:5173/candidate
   - Fill out the candidate form:
     - Name: "Alice Johnson"
     - City: "New York, NY"
     - Work Format: "Hybrid"
     - Experience: 7 years
     - Skills: Java, Spring Boot, PostgreSQL, Docker, AWS
     - Salary: $150,000
     - Resume text: "Senior Java developer with 7 years experience..."
   - Submit the form

3. **Start Chat Session**:
   - The system will create a dialog and start the AI chat
   - Answer the AI's questions about your experience
   - Complete the conversation flow

4. **View Match Results**:
   - After the chat, the system will compute match scores
   - View your compatibility with available positions

### Scenario 2: Employer Journey

1. **Login as Employer**:
   - Go to http://localhost:5173/login
   - Login with `employer@demo.com` / `password123`

2. **Create Job Vacancy**:
   - Navigate to http://localhost:5173/employer
   - Fill out the vacancy form:
     - Title: "Senior Java Backend Developer"
     - Location: "New York, NY"
     - Work Format: "Hybrid"
     - Experience: 5+ years
     - Required Skills: Java, Spring Boot, PostgreSQL, Docker, AWS
     - Salary: $120,000 - $180,000
     - Description: "We're looking for an experienced Java developer..."
   - Submit the form

3. **View Matched Candidates**:
   - The system will show candidates with match scores
   - Review candidate profiles and scores
   - See positive reasons, negative factors, and show-stoppers
   - Click to view chat transcripts

4. **Review Chat Transcripts**:
   - Click on candidate dialogs to see conversation history
   - Review how candidates answered AI questions
   - Make informed hiring decisions

### Scenario 3: Widget Integration

1. **Test Widget Embedding**:
   - Create a simple HTML file:
   ```html
   <!DOCTYPE html>
   <html>
   <head>
       <title>Widget Test</title>
   </head>
   <body>
       <h1>SmartBot Widget Test</h1>
       <script src="http://localhost:5173/widget.js"></script>
       <smartbot-widget 
           vacancy-id="1" 
           candidate-id="1"
           data-locale="en">
       </smartbot-widget>
   </body>
   </html>
   ```
   - Open the HTML file in a browser
   - Click the chat widget to start a conversation

2. **Widget API Testing**:
   ```javascript
   // Open widget programmatically
   window.SmartBot.open();
   
   // Close widget
   window.SmartBot.close();
   
   // Set locale
   window.SmartBot.setLocale('ru');
   ```

## 🔧 API Testing

### Authentication Flow

```bash
# Register new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123", "role": "employer"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'
```

### Candidate Operations

```bash
# Create candidate
curl -X POST http://localhost:8000/api/v1/candidates \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "city": "San Francisco",
    "skills": ["Python", "Django", "PostgreSQL"],
    "experience_years": 5
  }'
```

### Vacancy Operations

```bash
# Create vacancy (requires auth token)
curl -X POST http://localhost:8000/api/v1/vacancies \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "title": "Python Developer",
    "location": "Remote",
    "must_skills": ["Python", "Django"],
    "salary_min": 80000,
    "salary_max": 120000
  }'
```

### Matching Operations

```bash
# Start matching process
curl -X POST http://localhost:8000/api/v1/match/start \
  -H "Content-Type: application/json" \
  -d '{"candidate_id": 1, "vacancy_id": 1}'

# Compute match score
curl -X POST http://localhost:8000/api/v1/score/compute \
  -H "Content-Type: application/json" \
  -d '{"candidate_id": 1, "vacancy_id": 1}'
```

## 🧪 Testing Features

### 1. Multi-language Support
- Test chat in different languages (EN, RU, KZ)
- Verify language detection and response

### 2. AI Adapter Switching
- Set `USE_LLM=true` in environment
- Configure `GEMINI_API_KEY` or `OPENAI_API_KEY`
- Test with real AI vs mock responses

### 3. WebSocket Chat
- Test real-time chat functionality
- Verify message persistence
- Test connection handling

### 4. Scoring Algorithm
- Test different candidate-vacancy combinations
- Verify scoring logic and reason generation
- Test hard blockers and partial credit

## 📊 Expected Demo Results

After seeding, you should see:

- **2 Vacancies**: Java Backend, React Frontend
- **3 Candidates**: Alice (Java expert), Bob (React developer), Charlie (mismatch)
- **Match Scores**:
  - Alice + Java vacancy: ~85% (excellent match)
  - Bob + React vacancy: ~75% (good match)
  - Charlie + Java vacancy: ~25% (poor match)

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection**:
   - Ensure PostgreSQL is running
   - Check connection settings in `.env`

2. **WebSocket Issues**:
   - Verify Redis is running
   - Check WebSocket URL configuration

3. **Widget Not Loading**:
   - Ensure frontend is running on port 5173
   - Check CORS settings

4. **Authentication Errors**:
   - Verify JWT secret key is set
   - Check token expiration settings

### Debug Commands

```bash
# Check database connection
docker-compose exec postgres psql -U smartbot -d smartbot -c "SELECT 1;"

# Check Redis connection
docker-compose exec redis redis-cli ping

# View backend logs
docker-compose logs backend

# View frontend logs
docker-compose logs frontend
```

## 🎉 Success Criteria

The demo is successful when:

1. ✅ All services start without errors
2. ✅ Database is seeded with demo data
3. ✅ Authentication works for both roles
4. ✅ Candidate can create profile and start chat
5. ✅ Employer can create vacancy and view candidates
6. ✅ Chat conversations are saved and viewable
7. ✅ Match scores are calculated and displayed
8. ✅ Widget can be embedded and functions correctly
9. ✅ API endpoints return expected data
10. ✅ WebSocket chat works in real-time

## 📈 Next Steps

After the demo, consider:

1. **Production Deployment**: Set up proper environment variables, SSL, and monitoring
2. **AI Integration**: Configure real LLM providers for production use
3. **Advanced Features**: Add more sophisticated matching algorithms
4. **Analytics**: Implement usage tracking and performance metrics
5. **Mobile App**: Create React Native or Flutter mobile applications
