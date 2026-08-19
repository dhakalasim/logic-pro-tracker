import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

export interface YearData {
  year: number;
  days: string[];
  recorded: number;
  current_streak: number;
  best_streak: number;
  percent: number | null;
}

@Injectable({ providedIn: 'root' })
export class PracticeLogService {
  private readonly http = inject(HttpClient);

  getYear(year: number, todayIso: string): Observable<YearData> {
    return this.http.get<YearData>(`/api/years/${year}`, { params: { today: todayIso } });
  }

  toggleDay(iso: string, todayIso: string): Observable<YearData> {
    return this.http.post<YearData>(`/api/entries/${iso}/toggle`, {}, { params: { today: todayIso } });
  }
}
