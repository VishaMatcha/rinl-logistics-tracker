import { useState } from 'react';
import FleetSummary from './FleetSummary';

const AUTH_API_URL = 'http://localhost:8001/api/auth';

export default function App() {
  const [token, setToken] = useState<string | null>(null);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState<string | null>(null);

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    setLoginError(null);
    try {
      const response = await fetch(`${AUTH_API_URL}/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail ?? 'Login failed');
      }
      const data = await response.json();
      setToken(data.access_token);
    } catch (err) {
      setLoginError(err instanceof Error ? err.message : 'Login failed');
    }
  }

  return (
    <div style={{ padding: 32, fontFamily: 'sans-serif', background: '#0f1419', minHeight: '100vh' }}>
      <h2 style={{ color: '#e8edf2' }}>RINL React Widget Demo</h2>
      <p style={{ color: '#8b9aab', maxWidth: 480 }}>
        This standalone React app demonstrates an embeddable widget that talks directly to the
        same backend APIs as the Angular dashboard — useful for embedding fleet stats inside
        another internal tool.
      </p>

      {!token ? (
        <form onSubmit={handleLogin} style={{ marginBottom: 24 }}>
          <input
            type="email"
            placeholder="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            style={{ marginRight: 8, padding: 8 }}
          />
          <input
            type="password"
            placeholder="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={{ marginRight: 8, padding: 8 }}
          />
          <button type="submit" style={{ padding: '8px 16px' }}>
            Log in
          </button>
          {loginError && <p style={{ color: '#e74c3c' }}>{loginError}</p>}
        </form>
      ) : (
        <FleetSummary token={token} />
      )}
    </div>
  );
}
