import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { LocationPing, Shipment } from './shipment.models';

@Injectable({ providedIn: 'root' })
export class ShipmentService {
  private baseUrl = `${environment.trackingApiUrl}/shipments`;

  constructor(private http: HttpClient) {}

  list(): Observable<Shipment[]> {
    return this.http.get<Shipment[]>(this.baseUrl);
  }

  getById(id: number): Observable<Shipment> {
    return this.http.get<Shipment>(`${this.baseUrl}/${id}`);
  }

  updateStatus(id: number, status: string): Observable<Shipment> {
    return this.http.patch<Shipment>(`${this.baseUrl}/${id}/status`, { status });
  }

  getHistory(id: number, limit = 200): Observable<LocationPing[]> {
    return this.http.get<LocationPing[]>(`${this.baseUrl}/${id}/history?limit=${limit}`);
  }
}
