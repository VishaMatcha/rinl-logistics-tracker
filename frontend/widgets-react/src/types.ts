export interface Shipment {
  id: number;
  vehicle_id: string;
  origin: string;
  destination: string;
  status: 'in_transit' | 'delayed' | 'delivered';
  eta_variation_hours: number;
  traffic_congestion_level: number;
  fuel_consumption_rate: number;
  updated_at: string;
}
