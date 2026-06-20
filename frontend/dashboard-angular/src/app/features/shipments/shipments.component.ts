import { Component, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ShipmentService } from './shipment.service';
import { Shipment } from './shipment.models';
import { AuthService } from '../../core/auth/auth.service';

@Component({
  selector: 'app-shipments',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './shipments.component.html',
  styleUrl: './shipments.component.css',
})
export class ShipmentsComponent implements OnInit {
  shipments = signal<Shipment[]>([]);
  loading = signal(true);
  updatingId = signal<number | null>(null);

  constructor(private shipmentService: ShipmentService, public authService: AuthService) {}

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.loading.set(true);
    this.shipmentService.list().subscribe({
      next: (data) => {
        this.shipments.set(data);
        this.loading.set(false);
      },
      error: () => this.loading.set(false),
    });
  }

  markDelayed(shipment: Shipment): void {
    this.updateStatus(shipment, 'delayed');
  }

  markDelivered(shipment: Shipment): void {
    this.updateStatus(shipment, 'delivered');
  }

  private updateStatus(shipment: Shipment, status: string): void {
    this.updatingId.set(shipment.id);
    this.shipmentService.updateStatus(shipment.id, status).subscribe({
      next: (updated) => {
        this.shipments.set(this.shipments().map((s) => (s.id === updated.id ? updated : s)));
        this.updatingId.set(null);
      },
      error: () => this.updatingId.set(null),
    });
  }
}
