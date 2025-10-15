# Aethelred Dashboard

Modern, real-time dashboard for the Aethelred autonomous portfolio management system.

## Features

🎨 **Modern UI/UX**
- Glass morphism design
- Smooth animations with Framer Motion
- Responsive layout
- Dark mode optimized

📊 **Real-time Data Visualization**
- Interactive performance charts
- Live position tracking
- Trade signal monitoring
- Agent activity timeline

⚡ **Advanced Components**
- Portfolio overview cards
- Positions table with sorting
- Signal filtering and search
- Investment thesis display

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Animations**: Framer Motion
- **Icons**: Lucide React
- **API Client**: Axios

## Getting Started

### 1. Install Dependencies

```bash
npm install
# or
yarn install
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` to point to your backend API:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### 4. Build for Production

```bash
npm run build
npm start
```

## Project Structure

```
frontend/
├── src/
│   ├── app/              # Next.js app router pages
│   │   ├── page.tsx      # Main dashboard
│   │   ├── layout.tsx    # Root layout
│   │   └── globals.css   # Global styles
│   ├── components/       # React components
│   │   ├── Sidebar.tsx
│   │   ├── PortfolioOverview.tsx
│   │   ├── PerformanceChart.tsx
│   │   ├── PositionsTable.tsx
│   │   ├── SignalsPanel.tsx
│   │   ├── ThesisCard.tsx
│   │   └── AgentActivity.tsx
│   └── lib/
│       └── api.ts        # API client functions
├── public/               # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.mjs
```

## API Endpoints Used

The dashboard connects to these backend endpoints:

- `GET /api/portfolio/overview` - Portfolio summary
- `GET /api/portfolio/performance` - Historical performance
- `GET /api/signals` - Trade signals
- `GET /api/orders` - Order history
- `GET /api/orders/batches` - Order batches
- `GET /api/thesis/current` - Current investment thesis
- `GET /api/market/sentiment` - Market sentiment data
- `GET /api/stats/summary` - System statistics

## Customization

### Colors

Edit `tailwind.config.ts` to customize the color scheme:

```typescript
theme: {
  extend: {
    colors: {
      primary: { ... },
      success: { ... },
      danger: { ... },
    }
  }
}
```

### Components

All components are in `src/components/` and can be customized independently.

### Auto-refresh

Most components auto-refresh their data:
- Portfolio Overview: 5 seconds
- Signals: 10 seconds
- Agent Activity: 15 seconds

Adjust intervals in each component's `useEffect`.

## Performance Optimization

- Components use React `memo` for optimization
- Images use Next.js Image component
- API calls are debounced
- Charts use virtualization for large datasets

## Browser Support

- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari 14+

## License

MIT

