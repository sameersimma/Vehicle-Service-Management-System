import { useEffect, useState } from "react";
import RevenueChart from "./components/RevenueChart";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

const initialComponentForm = {
  name: "",
  component_type: "new",
  unit_price: "",
  details: "",
};

const initialVehicleForm = {
  registration_number: "",
  owner_name: "",
  model_name: "",
  issue_summary: "",
};

const initialIssueForm = {
  vehicle_id: "",
  title: "",
  description: "",
  resolution_type: "new",
  component_id: "",
  quantity: "1",
  labor_charge: "0",
};

const workflowItems = [
  "Register EV parts or workshop services",
  "Add fleet vehicle and service intake note",
  "Log issue with part or repair choice",
  "Simulate payment and track revenue",
];

function App() {
  const [components, setComponents] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [revenue, setRevenue] = useState({ daily: [], monthly: [], yearly: [], total_revenue: 0 });
  const [componentForm, setComponentForm] = useState(initialComponentForm);
  const [vehicleForm, setVehicleForm] = useState(initialVehicleForm);
  const [issueForm, setIssueForm] = useState(initialIssueForm);
  const [paymentVehicleId, setPaymentVehicleId] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [notice, setNotice] = useState({ type: "", message: "" });

  useEffect(() => {
    loadData();
  }, []);

  async function request(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, {
      headers: {
        "Content-Type": "application/json",
      },
      ...options,
    });

    let data = {};
    try {
      data = await response.json();
    } catch {
      data = {};
    }

    if (!response.ok) {
      throw new Error(extractError(data));
    }

    return data;
  }

  function extractError(data) {
    if (!data?.errors && !data?.message) {
      return "Request failed. Please try again.";
    }

    if (data?.message && !data?.errors) {
      return data.message;
    }

    if (Array.isArray(data.errors)) {
      return data.errors.join(", ");
    }

    if (typeof data.errors === "object") {
      return Object.entries(data.errors)
        .map(([field, value]) => `${field}: ${Array.isArray(value) ? value.join(", ") : value}`)
        .join(" | ");
    }

    return String(data.errors);
  }

  async function loadData() {
    try {
      setLoading(true);
      const [componentData, vehicleData, revenueData] = await Promise.all([
        request("/components/"),
        request("/vehicles/"),
        request("/revenue/"),
      ]);
      setComponents(componentData.components || []);
      setVehicles(vehicleData.vehicles || []);
      setRevenue(revenueData);
    } catch (error) {
      setNotice({ type: "error", message: error.message });
    } finally {
      setLoading(false);
    }
  }

  async function handleComponentSubmit(event) {
    event.preventDefault();
    try {
      setBusy("component");
      await request("/components/", {
        method: "POST",
        body: JSON.stringify(componentForm),
      });
      setComponentForm(initialComponentForm);
      setNotice({ type: "success", message: "Service item added." });
      await loadData();
    } catch (error) {
      setNotice({ type: "error", message: error.message });
    } finally {
      setBusy("");
    }
  }

  async function handleVehicleSubmit(event) {
    event.preventDefault();
    try {
      setBusy("vehicle");
      await request("/vehicles/", {
        method: "POST",
        body: JSON.stringify(vehicleForm),
      });
      setVehicleForm(initialVehicleForm);
      setNotice({ type: "success", message: "Fleet vehicle added." });
      await loadData();
    } catch (error) {
      setNotice({ type: "error", message: error.message });
    } finally {
      setBusy("");
    }
  }

  async function handleIssueSubmit(event) {
    event.preventDefault();
    try {
      setBusy("issue");
      await request("/issues/", {
        method: "POST",
        body: JSON.stringify(issueForm),
      });
      setIssueForm({ ...initialIssueForm, vehicle_id: issueForm.vehicle_id });
      setNotice({ type: "success", message: "Maintenance issue logged." });
      await loadData();
    } catch (error) {
      setNotice({ type: "error", message: error.message });
    } finally {
      setBusy("");
    }
  }

  async function handlePayment(event) {
    event.preventDefault();
    if (!paymentVehicleId) {
      return;
    }

    try {
      setBusy("payment");
      await request(`/vehicles/${paymentVehicleId}/pay/`, {
        method: "POST",
        body: JSON.stringify({}),
      });
      setPaymentVehicleId("");
      setNotice({ type: "success", message: "Payment recorded." });
      await loadData();
    } catch (error) {
      setNotice({ type: "error", message: error.message });
    } finally {
      setBusy("");
    }
  }

  async function handleSeedData() {
    try {
      setBusy("seed");
      const data = await request("/seed-demo/", {
        method: "POST",
        body: JSON.stringify({}),
      });
      setNotice({ type: "success", message: data.message });
      await loadData();
    } catch (error) {
      setNotice({ type: "error", message: error.message });
    } finally {
      setBusy("");
    }
  }

  const filteredComponents = components.filter(
    (component) => component.component_type === issueForm.resolution_type
  );
  const payableVehicles = vehicles.filter((vehicle) => vehicle.status === "open" && vehicle.issues.length);
  const openVehicles = vehicles.filter((vehicle) => vehicle.status === "open");
  const paidVehicles = vehicles.filter((vehicle) => vehicle.status === "paid");
  const isEmptyState = components.length === 0 && vehicles.length === 0;

  function formatCurrency(value) {
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      maximumFractionDigits: 0,
    }).format(value || 0);
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <div className="brand-row">
            <img src="/fynlogo.png" alt="Fyn Mobility" className="brand-logo" />
            <div>
              <p className="eyebrow">Fyn Mobility</p>
              <h1>EV Fleet Service Desk</h1>
            </div>
          </div>
          <p className="hero-copy">
            A simple operations view for last-mile electric fleet maintenance, service billing,
            and workshop revenue.
          </p>
        </div>
        <div className="topbar-meta">
          <button
            type="button"
            className="secondary-button"
            onClick={handleSeedData}
            disabled={busy === "seed" || !isEmptyState}
          >
            {busy === "seed" ? "Adding demo data..." : "Load Demo Data"}
          </button>
          <span>EV-as-a-Service workflow</span>
          <strong>{loading ? "Syncing..." : `${vehicles.length} fleet records`}</strong>
        </div>
      </header>

      <section className="summary-grid">
        <article className="summary-card accent-card">
          <span>Total Revenue</span>
          <strong>{formatCurrency(revenue.total_revenue)}</strong>
          <small>Paid service orders</small>
        </article>
        <article className="summary-card">
          <span>Open Jobs</span>
          <strong>{openVehicles.length}</strong>
          <small>Vehicles in workshop</small>
        </article>
        <article className="summary-card">
          <span>Closed Jobs</span>
          <strong>{paidVehicles.length}</strong>
          <small>Paid and completed</small>
        </article>
        <article className="summary-card">
          <span>Service Items</span>
          <strong>{components.length}</strong>
          <small>Parts and repair services</small>
        </article>
      </section>

      {notice.message ? <div className={`notice ${notice.type}`}>{notice.message}</div> : null}

      <main className="page-grid">
        <section className="left-column">
          <section className="panel intro-panel">
            <div className="panel-heading compact">
              <h2>Operations Flow</h2>
              <span>Modeled for EV fleet service</span>
            </div>
            <div className="mini-list">
              {workflowItems.map((item) => (
                <div key={item} className="mini-item">
                  {item}
                </div>
              ))}
            </div>
          </section>

          <section className="panel form-panel">
            <div className="panel-heading compact">
              <h2>Service Catalog</h2>
              <span>Parts or repair work</span>
            </div>
            <form className="stack-form dense-form" onSubmit={handleComponentSubmit}>
              <input
                placeholder="Item name"
                value={componentForm.name}
                onChange={(event) => setComponentForm({ ...componentForm, name: event.target.value })}
                required
              />
              <div className="two-col">
                <select
                  value={componentForm.component_type}
                  onChange={(event) =>
                    setComponentForm({ ...componentForm, component_type: event.target.value })
                  }
                >
                  <option value="new">New part</option>
                  <option value="repair">Repair service</option>
                </select>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="Price"
                  value={componentForm.unit_price}
                  onChange={(event) =>
                    setComponentForm({ ...componentForm, unit_price: event.target.value })
                  }
                  required
                />
              </div>
              <input
                placeholder="Short detail"
                value={componentForm.details}
                onChange={(event) => setComponentForm({ ...componentForm, details: event.target.value })}
              />
              <button type="submit" disabled={busy === "component"}>
                {busy === "component" ? "Saving..." : "Add item"}
              </button>
            </form>
          </section>

          <section className="panel form-panel">
            <div className="panel-heading compact">
              <h2>Fleet Intake</h2>
              <span>Register incoming vehicle</span>
            </div>
            <form className="stack-form dense-form" onSubmit={handleVehicleSubmit}>
              <div className="two-col">
                <input
                  placeholder="Vehicle ID / plate"
                  value={vehicleForm.registration_number}
                  onChange={(event) =>
                    setVehicleForm({ ...vehicleForm, registration_number: event.target.value })
                  }
                  required
                />
                <input
                  placeholder="Fleet owner or partner"
                  value={vehicleForm.owner_name}
                  onChange={(event) => setVehicleForm({ ...vehicleForm, owner_name: event.target.value })}
                />
              </div>
              <input
                placeholder="Model"
                value={vehicleForm.model_name}
                onChange={(event) => setVehicleForm({ ...vehicleForm, model_name: event.target.value })}
                required
              />
              <input
                placeholder="Service note"
                value={vehicleForm.issue_summary}
                onChange={(event) => setVehicleForm({ ...vehicleForm, issue_summary: event.target.value })}
                required
              />
              <button type="submit" disabled={busy === "vehicle"}>
                {busy === "vehicle" ? "Saving..." : "Add vehicle"}
              </button>
            </form>
          </section>

          <section className="panel form-panel">
            <div className="panel-heading compact">
              <h2>Maintenance Ticket</h2>
              <span>Assign part or repair</span>
            </div>
            <form className="stack-form dense-form" onSubmit={handleIssueSubmit}>
              <select
                value={issueForm.vehicle_id}
                onChange={(event) => setIssueForm({ ...issueForm, vehicle_id: event.target.value })}
                required
              >
                <option value="">Select vehicle</option>
                {vehicles.map((vehicle) => (
                  <option key={vehicle.id} value={vehicle.id}>
                    {vehicle.registration_number} - {vehicle.model_name}
                  </option>
                ))}
              </select>
              <div className="two-col">
                <input
                  placeholder="Issue title"
                  value={issueForm.title}
                  onChange={(event) => setIssueForm({ ...issueForm, title: event.target.value })}
                  required
                />
                <select
                  value={issueForm.resolution_type}
                  onChange={(event) =>
                    setIssueForm({
                      ...issueForm,
                      resolution_type: event.target.value,
                      component_id: "",
                    })
                  }
                >
                  <option value="new">New part</option>
                  <option value="repair">Repair service</option>
                </select>
              </div>
              <input
                placeholder="Description"
                value={issueForm.description}
                onChange={(event) => setIssueForm({ ...issueForm, description: event.target.value })}
                required
              />
              <div className="three-col">
                <select
                  value={issueForm.component_id}
                  onChange={(event) => setIssueForm({ ...issueForm, component_id: event.target.value })}
                  required
                >
                  <option value="">Select item</option>
                  {filteredComponents.map((component) => (
                    <option key={component.id} value={component.id}>
                      {component.name}
                    </option>
                  ))}
                </select>
                <input
                  type="number"
                  min="1"
                  step="1"
                  placeholder="Qty"
                  value={issueForm.quantity}
                  onChange={(event) => setIssueForm({ ...issueForm, quantity: event.target.value })}
                  required
                />
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="Labor"
                  value={issueForm.labor_charge}
                  onChange={(event) => setIssueForm({ ...issueForm, labor_charge: event.target.value })}
                  required
                />
              </div>
              <button
                type="submit"
                disabled={busy === "issue" || !vehicles.length || !filteredComponents.length}
              >
                {busy === "issue" ? "Saving..." : "Add ticket"}
              </button>
            </form>
          </section>

          <section className="panel form-panel">
            <div className="panel-heading compact">
              <h2>Payment</h2>
              <span>Close service order</span>
            </div>
            <form className="stack-form dense-form" onSubmit={handlePayment}>
              <select
                value={paymentVehicleId}
                onChange={(event) => setPaymentVehicleId(event.target.value)}
              >
                <option value="">Select open vehicle</option>
                {payableVehicles.map((vehicle) => (
                  <option key={vehicle.id} value={vehicle.id}>
                    {vehicle.registration_number} - {formatCurrency(vehicle.total_amount)}
                  </option>
                ))}
              </select>
              <button type="submit" disabled={busy === "payment" || !paymentVehicleId}>
                {busy === "payment" ? "Processing..." : "Record payment"}
              </button>
            </form>
          </section>
        </section>

        <section className="right-column">
          <section className="panel tracker-panel">
            <div className="panel-heading compact">
              <h2>Fleet Maintenance Queue</h2>
              <span>{loading ? "Loading..." : `${vehicles.length} vehicles`}</span>
            </div>
            <div className="vehicle-list compact-list">
              {vehicles.length ? (
                vehicles.map((vehicle) => (
                  <article key={vehicle.id} className="vehicle-card compact-card">
                    <div className="vehicle-topline compact-row">
                      <div>
                        <h3>{vehicle.registration_number}</h3>
                        <p>
                          {vehicle.model_name}
                          {vehicle.owner_name ? ` â€¢ ${vehicle.owner_name}` : ""}
                        </p>
                      </div>
                      <div className="card-meta">
                        <span className={`status-pill ${vehicle.status}`}>{vehicle.status_label}</span>
                        <strong>{formatCurrency(vehicle.total_amount)}</strong>
                      </div>
                    </div>
                    <p className="summary compact-summary">{vehicle.issue_summary}</p>
                    <div className="issue-tags compact-tags">
                      {vehicle.issues.length ? (
                        vehicle.issues.map((issue) => (
                          <div key={issue.id} className="issue-chip compact-chip">
                            <strong>{issue.title}</strong>
                            <span>
                              {issue.component_name} â€¢ {issue.quantity} qty â€¢ {formatCurrency(issue.total_amount)}
                            </span>
                          </div>
                        ))
                      ) : (
                        <p className="empty-text">No maintenance ticket yet.</p>
                      )}
                    </div>
                  </article>
                ))
              ) : (
                <p className="empty-text">Use Load Demo Data or add records manually to start.</p>
              )}
            </div>
          </section>

          <section className="panel charts-panel">
            <div className="panel-heading compact">
              <h2>Revenue Overview</h2>
              <span>Daily, monthly and yearly</span>
            </div>
            <div className="charts-grid compact-charts">
              <RevenueChart title="Daily" data={revenue.daily || []} color="#101828" />
              <RevenueChart title="Monthly" data={revenue.monthly || []} color="#667085" />
              <RevenueChart title="Yearly" data={revenue.yearly || []} color="#16a34a" />
            </div>
          </section>
        </section>
      </main>
    </div>
  );
}

export default App;