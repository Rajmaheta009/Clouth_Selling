import { SpeedInsights } from '@vercel/speed-insights/react';
import AppRoutes from "./pages/AppRoutes";

function App() {
  return (
    <>
      <AppRoutes />
      <SpeedInsights />
    </>
  );
}

export default App;
