import { Injectable } from '@angular/core';
import { BehaviorSubject } from 'rxjs';

export type NotificationType = 'success' | 'error' | 'info';
export interface Notification { id: number; type: NotificationType; message: string }

@Injectable({ providedIn: 'root' })
export class NotificationService {
  private nextId = 1;
  private _notifications = new BehaviorSubject<Notification[]>([]);
  notifications$ = this._notifications.asObservable();

  show(type: NotificationType, message: string) {
    const id = this.nextId++;
    const list = [...this._notifications.value, { id, type, message }];
    this._notifications.next(list);
    setTimeout(() => this.dismiss(id), 5000);
  }

  dismiss(id: number) {
    this._notifications.next(this._notifications.value.filter(n => n.id !== id));
  }

  clear() {
    this._notifications.next([]);
  }
}
