import { Component, OnDestroy, OnInit, computed, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Subscription } from 'rxjs';
import { ShipmentService } from '../shipments/shipment.service';
import { Shipment } from '../shipments/shipment.models';
import { WebSocketService } from './websocket.service';

interface TrackedVehicle {
  shipmentId: number;
  vehicleId: string;
  latitude: number;
  longitude: number;
  status: string;
  lastUpdated: Date;
}

@Component({
  selector: 'app-live-map',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './live-map.component.html',
  styleUrl: './live-map.component.css',
})
export class LiveMapComponent implements OnInit, OnDestroy {
  // Keyed by shipment id so each new ping updates the SAME marker instead
  // of creating duplicates.
  vehicles = signal<Map<number, TrackedVehicle>>(new Map());
  connectionStatus = signal<'connecting' | 'live' | 'disconnected'>('connecting');

  private wsSubscription?: Subscription;

  // Bounding box used to project lat/lng onto our simple SVG map.
  // Tuned for the Southern California region in the seed dataset —
  // adjust if you load a dataset covering a different area.
  private readonly bounds = { minLat: 32.0, maxLat: 39.0, minLng: -123.0, maxLng: -116.5 };

  constructor(private shipmentService: ShipmentService, private wsService: WebSocketService) {}

  ngOnInit(): void {
    // Seed initial marker positions from the REST API so the map isn't
    // empty while waiting for the first WebSocket tick.
    this.shipmentService.list().subscribe((shipments: Shipment[]) => {
      const map = new Map<number, TrackedVehicle>();
      shipments.forEach((s) => {
        map.set(s.id, {
          shipmentId: s.id,
          vehicleId: s.vehicle_id,
          latitude: (this.bounds.minLat + this.bounds.maxLat) / 2,
          longitude: (this.bounds.minLng + this.bounds.maxLng) / 2,
          status: s.status,
          lastUpdated: new Date(s.updated_at),
        });
      });
      this.vehicles.set(map);
    });

    this.wsService.connect();
    this.connectionStatus.set('connecting');

    this.wsSubscription = this.wsService.events$.subscribe((event) => {
      this.connectionStatus.set('live');

      if (event.type === 'location_update' && event.latitude !== undefined && event.longitude !== undefined) {
        const current = new Map(this.vehicles());
        current.set(event.shipment_id, {
          shipmentId: event.shipment_id,
          vehicleId: event.vehicle_id,
          latitude: event.latitude,
          longitude: event.longitude,
          status: event.status ?? current.get(event.shipment_id)?.status ?? 'in_transit',
          lastUpdated: new Date(),
        });
        this.vehicles.set(current);
      }

      if (event.type === 'status_update') {
        const current = new Map(this.vehicles());
        const existing = current.get(event.shipment_id);
        if (existing) {
          current.set(event.shipment_id, { ...existing, status: event.status ?? existing.status });
          this.vehicles.set(current);
        }
      }
    });
  }

  /** Converts a real lat/lng into an x/y percentage position on the SVG map. */
  projectToMap(vehicle: TrackedVehicle): { x: number; y: number } {
    const x = ((vehicle.longitude - this.bounds.minLng) / (this.bounds.maxLng - this.bounds.minLng)) * 100;
    const y = (1 - (vehicle.latitude - this.bounds.minLat) / (this.bounds.maxLat - this.bounds.minLat)) * 100;
    return { x: Math.min(98, Math.max(2, x)), y: Math.min(98, Math.max(2, y)) };
  }

  vehicleList(): TrackedVehicle[] {
    return Array.from(this.vehicles().values());
  }

  /**
   * Precomputes screen x/y for every vehicle as a plain array, so the
   * template can do `@for (v of vehiclesWithPosition())` without needing
   * `@let` (kept off this template for max compatibility across Angular
   * 18.x patch versions — @let only stabilized in Angular 19).
   */
  vehiclesWithPosition = computed(() => {
    return this.vehicleList().map((vehicle) => {
      const pos = this.projectToMap(vehicle);
      return { ...vehicle, x: pos.x, y: pos.y };
    });
  });

  statusColor(status: string): string {
    switch (status) {
      case 'delayed':
        return 'var(--color-warning)';
      case 'delivered':
        return 'var(--color-success)';
      default:
        return 'var(--color-primary)';
    }
  }

  ngOnDestroy(): void {
    this.wsSubscription?.unsubscribe();
    this.wsService.disconnect();
  }
}
