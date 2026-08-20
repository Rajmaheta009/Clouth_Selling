import { Analytics } from '@vercel/analytics/react';
import AppRoutes from "./pages/AppRoutes";

function App() {
  return (
    <>
      <AppRoutes />
      <Analytics />
    </>
  );
}

export default App;
