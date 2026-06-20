import { useShipments } from './useShipments';
import type { Shipment } from './types';
import './FleetSummary.css';

interface FleetSummaryProps {
  /** JWT access token obtained from auth-service /api/auth/login */
  token: string | null;
}

function countByStatus(shipments: Shipment[], status: Shipment['status']): number {
  return shipments.filter((s) => s.status === status).length;
}

export default function FleetSummary({ token }: FleetSummaryProps) {
  const { shipments, loading, error, refetch } = useShipments(token);

  if (loading) {
    return <div className="fleet-summary fleet-summary--loading">Loading fleet data…</div>;
  }

  if (error) {
    return (
      <div className="fleet-summary fleet-summary--error">
        <p>Couldn't load fleet data: {error}</p>
        <button onClick={refetch}>Retry</button>
      </div>
    );
  }

  const inTransit = countByStatus(shipments, 'in_transit');
  const delayed = countByStatus(shipments, 'delayed');
  const delivered = countByStatus(shipments, 'delivered');

  return (
    <div className="fleet-summary">
      <h3>Fleet Summary</h3>
      <div className="fleet-summary__stats">
        <div className="stat">
          <span className="stat__value stat__value--transit">{inTransit}</span>
          <span className="stat__label">In transit</span>
        </div>
        <div className="stat">
          <span className="stat__value stat__value--delayed">{delayed}</span>
          <span className="stat__label">Delayed</span>
        </div>
        <div className="stat">
          <span className="stat__value stat__value--delivered">{delivered}</span>
          <span className="stat__label">Delivered</span>
        </div>
      </div>

      <ul className="fleet-summary__list">
        {shipments.slice(0, 6).map((s) => (
          <li key={s.id}>
            <span className="vehicle-id">{s.vehicle_id}</span>
            <span className={`badge badge--${s.status}`}>{s.status.replace('_', ' ')}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
