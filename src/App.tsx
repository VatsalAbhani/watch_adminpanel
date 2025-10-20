import { useState, useEffect, createContext, useContext, type ReactNode } from "react";

// Prefer Vite env: define VITE_API_BASE in your `.env`
const DEFAULT_API_BASE = (import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:8000").replace(/\/+$/, "");

/* ----------------------- API Client ----------------------- */
type ApiFetchOptions = {
  method?: string;
  body?: unknown;
  token?: string | null;
  qs?: Record<string, string | number>;
};

type ApiError = Error & { status?: number; data?: unknown };

async function apiFetch<T = any>(path: string, { method = "GET", body, token, qs }: ApiFetchOptions = {}): Promise<T> {
  let url = `${DEFAULT_API_BASE}${path}`;
  if (qs && Object.keys(qs).length) {
    const params = new URLSearchParams(Object.entries(qs).map(([k, v]) => [k, String(v)]));
    url += `?${params.toString()}`;
  }
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(url, { method, headers, body: body ? JSON.stringify(body) : undefined });
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch (e) { data = text; }
  if (!res.ok) {
    const err = new Error(data?.detail?.message || (data?.detail ?? res.statusText) || 'API error') as ApiError;
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data as T;
}

/* ----------------------- Auth Context ----------------------- */
type AuthUser = { email: string };
type AuthContextType = {
  token: string | null;
  user: AuthUser | null;
  login: (email: string, password: string) => Promise<unknown>;
  logout: () => void;
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);
export function useAuth(): AuthContextType {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('AuthContext not provided');
  return ctx;
}

function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("admin_token") || null);
  const [user, setUser] = useState<AuthUser | null>(() => JSON.parse(localStorage.getItem("admin_user") || "null"));

  useEffect(() => {
    if (token) localStorage.setItem("admin_token", token); else localStorage.removeItem("admin_token");
  }, [token]);
  useEffect(() => {
    if (user) localStorage.setItem("admin_user", JSON.stringify(user)); else localStorage.removeItem("admin_user");
  }, [user]);

  async function login(email: string, password: string) {
    const res = await apiFetch<any>('/auth/login', { method: 'POST', body: { email, password } });
    const access: string | undefined = (res as any)?.access_token || (res as any)?.token || (res as any)?.token?.access_token;
    if (!access) throw new Error('No access token returned from /auth/login');
    setToken(access);
    // For demo purposes, we set the user's email from the token
    setUser({ email });
    return res;
  }

  function logout() { setToken(null); setUser(null); }

  return (
    <AuthContext.Provider value={{ token, user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

/* ----------------------- Protected Route (simple) ----------------------- */
function Protected({ children }: { children: ReactNode }) {
  const { token } = useAuth();
  if (!token) return <LoginPage />;
  return children;
}

/* ----------------------- UI Components ----------------------- */
type RouteKey = 'watches' | 'orders' | 'sell-requests' | 'payments';

function Nav({ onNav }: { onNav: (r: RouteKey) => void }) {
  const { logout, user } = useAuth();
  return (
    <nav className="bg-white shadow p-4 flex items-center justify-between">
      <div className="flex items-center gap-4">
        <h1 className="text-xl font-semibold">WatchStore Admin</h1>
        <button onClick={() => onNav('watches')} className="text-sm">Watches</button>
        <button onClick={() => onNav('orders')} className="text-sm">Orders</button>
        <button onClick={() => onNav('sell-requests')} className="text-sm">Sell Requests</button>
        <button onClick={() => onNav('payments')} className="text-sm">Payments</button>
      </div>
      <div className="flex items-center gap-4">
        <div className="text-sm text-gray-600">{user?.email}</div>
        <button onClick={logout} className="px-3 py-1 border rounded">Logout</button>
      </div>
    </nav>
  );
}

/* ----------------------- Login Page ----------------------- */
function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState<string>('admin@example.com');
  const [password, setPassword] = useState<string>('securepassword');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await login(email, password);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Login failed';
      setError(message);
    } finally { setLoading(false); }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <form onSubmit={handleSubmit} className="bg-white p-8 rounded shadow w-full max-w-md">
        <h2 className="text-2xl mb-4">Admin Login</h2>
        {error && <div className="mb-2 text-red-600">{error}</div>}
        <label className="block mb-2">Email<input className="w-full p-2 border rounded" value={email} onChange={e => setEmail(e.target.value)} /></label>
        <label className="block mb-4">Password<input type="password" className="w-full p-2 border rounded" value={password} onChange={e => setPassword(e.target.value)} /></label>
        <div className="flex justify-between items-center">
          <button type="submit" disabled={loading} className="px-4 py-2 bg-blue-600 text-white rounded">{loading ? 'Signing in...' : 'Sign in'}</button>
          <div className="text-sm text-gray-500">Use admin credentials</div>
        </div>
      </form>
    </div>
  );
}

/* ----------------------- Watches List & Form ----------------------- */
type Watch = { id: number; brand: string; model: string; price: number; description?: string; image_url?: string; stock_quantity?: number };

function WatchesPage() {
  const { token } = useAuth();
  const [watches, setWatches] = useState<Watch[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [editing, setEditing] = useState<Partial<Watch> & { id?: number } | null>(null);
  const [query] = useState<{ skip: number; limit: number }>({ skip: 0, limit: 100 });

  async function load() {
    setLoading(true);
    try {
      const data = await apiFetch<Watch[]>('/admin/watches', { token, qs: query });
      setWatches(data || []);
    } catch (err) {
      console.error(err);
      const message = err instanceof Error ? err.message : '';
      alert('Failed to load watches: ' + message);
    } finally { setLoading(false); }
  }
  useEffect(() => { load(); }, [token]);

  async function handleDelete(id: number) {
    if (!confirm('Delete this watch?')) return;
    try {
      await apiFetch(`/admin/watches/${id}`, { method: 'DELETE', token });
      setWatches(prev => prev.filter(w => w.id !== id));
    } catch (err) {
      const message = err instanceof Error ? err.message : '';
      alert('Delete failed: ' + message);
    }
  }

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-semibold">Watches</h2>
        <button onClick={() => setEditing({})} className="px-3 py-1 border rounded">+ New Watch</button>
      </div>

      {editing ? <WatchForm token={token} initial={editing} onSaved={() => { setEditing(null); load(); }} onCancel={() => setEditing(null)} /> : (
        <div>
          {loading ? <div>Loading...</div> : (
            <table className="w-full table-auto border-collapse">
              <thead>
                <tr className="text-left border-b"><th className="p-2">ID</th><th>Brand</th><th>Model</th><th>Price</th><th>Stock</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {watches.map(w => (
                  <tr key={w.id} className="border-b">
                    <td className="p-2">{w.id}</td>
                    <td className="p-2">{w.brand}</td>
                    <td className="p-2">{w.model}</td>
                    <td className="p-2">{w.price}</td>
                    <td className="p-2">{w.stock_quantity ?? 0}</td>
                    <td className="p-2">
                      <button onClick={() => setEditing(w)} className="mr-2 px-2 py-1 border rounded">Edit</button>
                      <button onClick={() => handleDelete(w.id)} className="px-2 py-1 border rounded">Delete</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}

function WatchForm({ token, initial = {}, onSaved, onCancel }:
  { token: string | null; initial?: Partial<Watch> & { id?: number }; onSaved: (saved: Watch) => void; onCancel: () => void }) {
  const [form, setForm] = useState<{ id?: number; brand: string; model: string; price: number; description: string; image_url: string; stock_quantity: number }>(
    { id: initial.id, brand: initial.brand ?? '', model: initial.model ?? '', price: (initial as Watch).price ?? 0, description: initial.description ?? '', image_url: initial.image_url ?? '', stock_quantity: initial.stock_quantity ?? 0 }
  );
  const [loading, setLoading] = useState<boolean>(false);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoading(true);
    try {
      if (form.id) {
        const saved = await apiFetch<Watch>(`/admin/watches/${form.id}`, { method: 'PUT', body: form, token });
        onSaved && onSaved(saved);
      } else {
        const saved = await apiFetch<Watch>('/admin/watches', { method: 'POST', body: form, token });
        onSaved && onSaved(saved);
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : '';
      alert('Save failed: ' + message);
    }
    finally { setLoading(false); }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white p-4 rounded shadow">
      <div className="grid grid-cols-2 gap-4">
        <label>Brand<input value={form.brand} onChange={e => setForm({ ...form, brand: e.target.value })} className="p-2 border rounded w-full" required /></label>
        <label>Model<input value={form.model} onChange={e => setForm({ ...form, model: e.target.value })} className="p-2 border rounded w-full" required /></label>
        <label>Price<input type="number" value={form.price} onChange={e => setForm({ ...form, price: Number(e.target.value) })} className="p-2 border rounded w-full" required /></label>
        <label>Stock Quantity<input type="number" value={form.stock_quantity} onChange={e => setForm({ ...form, stock_quantity: Number(e.target.value) })} className="p-2 border rounded w-full" /></label>
        <label className="col-span-2">Description<textarea value={form.description || ''} onChange={e => setForm({ ...form, description: e.target.value })} className="p-2 border rounded w-full" /></label>
        <label className="col-span-2">Image URL<input value={form.image_url || ''} onChange={e => setForm({ ...form, image_url: e.target.value })} className="p-2 border rounded w-full" /></label>
      </div>
      <div className="mt-4 flex gap-2">
        <button className="px-3 py-1 bg-green-600 text-white rounded" disabled={loading}>{loading ? 'Saving...' : 'Save'}</button>
        <button type="button" onClick={onCancel} className="px-3 py-1 border rounded">Cancel</button>
      </div>
    </form>
  );
}

/* ----------------------- Orders Page ----------------------- */
type Order = { id: number; user?: { email?: string }; watch?: { brand?: string; model?: string }; quantity: number; total_price: number; status: string; created_at: string };

function OrdersPage() {
  const { token } = useAuth();
  const [orders, setOrders] = useState<Order[]>([]);
  useEffect(() => {
    (async () => {
      try { const data = await apiFetch<Order[]>('/admin/orders', { token }); setOrders(data || []); } catch (e) { console.error(e); const message = e instanceof Error ? e.message : ''; alert('Failed to load orders: ' + message); }
    })();
  }, [token]);

  return (
    <div className="p-6">
      <h2 className="text-xl mb-4">Orders</h2>
      <table className="w-full table-auto border-collapse">
        <thead><tr className="border-b"><th>ID</th><th>User</th><th>Watch</th><th>Qty</th><th>Total</th><th>Status</th><th>Created</th></tr></thead>
        <tbody>
          {orders.map(o => (
            <tr key={o.id} className="border-b"><td className="p-2">{o.id}</td><td className="p-2">{o.user?.email}</td><td className="p-2">{o.watch?.brand} {o.watch?.model}</td><td className="p-2">{o.quantity}</td><td className="p-2">{o.total_price}</td><td className="p-2">{o.status}</td><td className="p-2">{o.created_at}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* ----------------------- Sell Requests Page ----------------------- */
type SellRequest = { id: number; brand: string; model: string; asking_price: number; status: string };

function SellRequestsPage() {
  const { token } = useAuth();
  const [requests, setRequests] = useState<SellRequest[]>([]);
  useEffect(() => {
    (async () => {
      try { const data = await apiFetch<SellRequest[]>('/admin/sell-requests', { token }); setRequests(data || []); } catch (e) { console.error(e); const message = e instanceof Error ? e.message : ''; alert('Failed to load sell requests: ' + message); }
    })();
  }, [token]);

  async function updateRequest(id: number, status: string) {
    try {
      const res = await apiFetch<SellRequest>(`/admin/sell-requests/${id}`, { method: 'PUT', body: { status }, token });
      setRequests(prev => prev.map(r => r.id === id ? res : r));
    } catch (e) { const message = e instanceof Error ? e.message : ''; alert('Update failed: ' + message); }
  }

  return (
    <div className="p-6">
      <h2 className="text-xl mb-4">Sell Requests</h2>
      <table className="w-full table-auto border-collapse">
        <thead><tr className="border-b"><th>ID</th><th>Brand</th><th>Model</th><th>Ask</th><th>Status</th><th>Actions</th></tr></thead>
        <tbody>
          {requests.map(r => (
            <tr key={r.id} className="border-b"><td className="p-2">{r.id}</td><td className="p-2">{r.brand}</td><td className="p-2">{r.model}</td><td className="p-2">{r.asking_price}</td><td className="p-2">{r.status}</td><td className="p-2"><button onClick={() => updateRequest(r.id, 'approved')} className="mr-2 px-2 py-1 border rounded">Accept</button><button onClick={() => updateRequest(r.id, 'rejected')} className="px-2 py-1 border rounded">Reject</button></td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* ----------------------- Payments Page ----------------------- */
type Payment = { id: number; order_id: number; amount: number; payment_method: string; payment_status: string; created_at: string };

function PaymentsPage() {
  const { token } = useAuth();
  const [payments, setPayments] = useState<Payment[]>([]);
  useEffect(() => {
    (async () => {
      // This correctly uses /payments/my-payments, as no /admin/payments endpoint exists in the backend
      try { const data = await apiFetch<Payment[]>('/payments/my-payments', { token }); setPayments(data || []); } catch (e) { console.error(e); const message = e instanceof Error ? e.message : ''; alert('Failed to load payments: ' + message); }
    })();
  }, [token]);

  return (
    <div className="p-6">
      <h2 className="text-xl mb-4">Payments (Showing Admin's Payments)</h2>
      <table className="w-full table-auto border-collapse">
        <thead><tr className="border-b"><th>ID</th><th>Order</th><th>Amount</th><th>Method</th><th>Status</th><th>Created</th></tr></thead>
        <tbody>
          {payments.map(p => (
            <tr key={p.id} className="border-b"><td className="p-2">{p.id}</td><td className="p-2">{p.order_id}</td><td className="p-2">{p.amount}</td><td className="p-2">{p.payment_method}</td><td className="p-2">{p.payment_status}</td><td className="p-2">{p.created_at}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* ----------------------- Main App ----------------------- */
export default function App() {
  const [route, setRoute] = useState<RouteKey>('watches');
  return (
    <AuthProvider>
      <AppInner route={route} onNav={setRoute} />
    </AuthProvider>
  );
}

function AppInner({ route, onNav }: { route: RouteKey; onNav: (r: RouteKey) => void }) {
  return (
    <div className="min-h-screen bg-gray-100">
      <Protected>
        <Nav onNav={onNav} />
        <main className="p-6">
          {route === 'watches' && <WatchesPage />}
          {route === 'orders' && <OrdersPage />}
          {route === 'sell-requests' && <SellRequestsPage />}
          {route === 'payments' && <PaymentsPage />}
        </main>
      </Protected>
    </div>
  );
}