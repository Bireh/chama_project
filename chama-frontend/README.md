# Chama React Frontend

Modern React SPA for the Chama Savings & Loans application with M-Pesa integration.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
npm install axios react-router-dom @tanstack/react-query
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

### 2. Configure Environment
Create `.env` file:
```
VITE_API_URL=http://localhost:8000/api
```

### 3. Configure Tailwind CSS
Update `tailwind.config.js`:
```javascript
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: {} },
  plugins: [],
}
```

Add to `src/index.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

### 4. Run Development Server
```bash
npm run dev
```

## 📁 Project Structure
```
src/
├── components/          # React components
│   ├── auth/           # Login, Register
│   ├── dashboard/      # Dashboard views
│   ├── contributions/  # Contribution & M-Pesa payment
│   ├── loans/          # Loan management
│   └── layout/         # Navbar, Footer
├── services/            # API services
├── context/             # React Context (Auth)
└── App.jsx             # Main app with routing
```

## 🔑 Key Features

- **JWT Authentication** with automatic token refresh
- **M-Pesa Payments** with STK Push integration
- **Loan Management** with eligibility checking
- **Real-time Updates** with React Query
- **Responsive Design** with Tailwind CSS

## 📖 API Integration

All API calls are made through the centralized `api.js` service which handles:
- JWT token attachment
- Auto token refresh on 401
- Request/response interceptors

See [`walkthrough.md`](file:///C:/Users/Admin/.gemini/antigravity/brain/87ba90c5-4259-46ef-b2ab-fa213ca721b5/walkthrough.md) for detailed examples.

## 🏗️ Building Components

Example components are provided in the walkthrough:
- Auth Context with login/logout/register
- M-Pesa Payment Component with status polling
- API Service with token management

Follow the patterns to build remaining components.

## 📱 M-Pesa Integration

The M-Pesa payment flow:
1. User enters phone & amount
2. STK Push initiated via API
3. User enters PIN on phone
4. Frontend polls for status
5. Shows success/failure message

## 🛠️ Development

```bash
npm run dev      # Start dev server
npm run build    # Build for production
npm run preview  # Preview production build
```

##Backend Setup

Make sure Django backend is running:
```bash
cd ../
python manage.py runserver
```

Backend API: `http://localhost:8000/api/`

## 📚 Documentation

- Full walkthrough: See `walkthrough.md` artifact
- API endpoints: Django backend at `/api/`
- Implementation plan: See `implementation_plan.md` artifact
