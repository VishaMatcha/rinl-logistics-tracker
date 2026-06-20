import { useEffect, useState, useCallback } from 'react';
import type { Shipment } from './types';

const TRACKING_API_URL = 'http://localhost:8002/api';

/**
 * Polls the tracking-service every few seconds for the shipment list.
 * This widget deliberately does NOT use a WebSocket (that's the
 * Angular dashboard's job) — it demonstrates that React can be a
 * lightweight, independent panel embedded anywhere (e.g. an internal
 * tools page, a different product) that just needs occasional refreshes,
 * not a full live feed.
 */
export function useShipments(token: string | null, pollIntervalMs = 5000) {
  const [shipments, setShipments] = useState<Shipment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchShipments = useCallback(async () => {
    if (!token) {
      setError('No access token provided');
      setLoading(false);
      return;
    }
    try {
      const response = await fetch(`${TRACKING_API_URL}/shipments`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }
      const data: Shipment[] = await response.json();
      setShipments(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    fetchShipments();
    const intervalId = setInterval(fetchShipments, pollIntervalMs);
    return () => clearInterval(intervalId);
  }, [fetchShipments, pollIntervalMs]);

  return { shipments, loading, error, refetch: fetchShipments };
}
