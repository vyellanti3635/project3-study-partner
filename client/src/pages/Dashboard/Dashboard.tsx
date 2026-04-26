import { Navbar } from '../../components/Navbar/Navbar';
import { useAuth } from '../../auth/AuthContext';

// STUB: This is a throwaway placeholder for Phase 5 Gate D testing.
// Phase 6 replaces this with the full Dashboard (stat cards, due-today table, etc.)
export function Dashboard() {
  const auth = useAuth();
  const name = auth.status === 'authenticated' ? auth.user.name : '';

  return (
    <div>
      <Navbar variant="auth" />
      <div className="container mt-5">
        <h1>Dashboard coming soon</h1>
        {name && <p className="text-muted">Welcome, {name}. The full dashboard is coming in Phase 6.</p>}
      </div>
    </div>
  );
}
