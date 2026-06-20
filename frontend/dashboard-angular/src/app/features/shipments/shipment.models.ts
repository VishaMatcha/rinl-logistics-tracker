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

export interface LocationPing {
  id: number;
  shipment_id: number;
  latitude: number;
  longitude: number;
  recorded_at: string;
}

export interface LiveLocationEvent {
  type: 'location_update' | 'status_update';
  shipment_id: number;
  vehicle_id: string;
  latitude?: number;
  longitude?: number;
  recorded_at?: string;
  status?: string;
}
