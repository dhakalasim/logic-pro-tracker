import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { PracticeLogService, YearData } from './practice-log.service';

interface CellVM {
  day: number;
  iso: string;
  label: string;
  exists: boolean;
  checked: boolean;
  future: boolean;
  isToday: boolean;
}

interface TrackVM {
  name: string;
  fraction: string;
  cells: CellVM[];
}

const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const MONTH_LABELS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

function startOfDay(d: Date): Date {
  const c = new Date(d);
  c.setHours(0, 0, 0, 0);
  return c;
}

function pad(n: number): string {
  return n < 10 ? '0' + n : '' + n;
}

function toISO(d: Date): string {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

function daysInMonth(year: number, monthIndex: number): number {
  return new Date(year, monthIndex + 1, 0).getDate();
}

@Component({
  selector: 'app-root',
  imports: [],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App implements OnInit {
  private readonly service = inject(PracticeLogService);
  private readonly today = startOfDay(new Date());
  private readonly todayISO = toISO(this.today);

  protected readonly dayRange = Array.from({ length: 31 }, (_, i) => i + 1);

  protected readonly year = signal(this.today.getFullYear());
  protected readonly data = signal<YearData | null>(null);
  protected readonly errorMsg = signal<string | null>(null);

  protected readonly tracks = computed<TrackVM[]>(() => {
    const checkedSet = new Set(this.data()?.days ?? []);
    const y = this.year();

    return MONTHS.map((name, m) => {
      const dim = daysInMonth(y, m);
      let monthChecked = 0;

      const cells: CellVM[] = this.dayRange.map((day) => {
        if (day > dim) {
          return { day, iso: '', label: '', exists: false, checked: false, future: false, isToday: false };
        }
        const date = new Date(y, m, day);
        const iso = toISO(date);
        const checked = checkedSet.has(iso);
        if (checked) monthChecked++;
        return {
          day,
          iso,
          label: `${MONTH_LABELS[m]} ${day}, ${y}`,
          exists: true,
          checked,
          future: date > this.today,
          isToday: iso === this.todayISO,
        };
      });

      return { name, fraction: `${monthChecked}/${dim}`, cells };
    });
  });

  protected readonly percentLabel = computed(() => {
    const p = this.data()?.percent;
    return p === null || p === undefined ? '—' : `${p}%`;
  });

  ngOnInit(): void {
    this.loadYear();
  }

  protected prevYear(): void {
    this.year.update((y) => y - 1);
    this.loadYear();
  }

  protected nextYear(): void {
    this.year.update((y) => y + 1);
    this.loadYear();
  }

  protected toggle(cell: CellVM): void {
    if (!cell.exists || cell.future) return;
    this.service.toggleDay(cell.iso, this.todayISO).subscribe({
      next: (d) => this.data.set(d),
      error: () => this.errorMsg.set('Could not save that day — check the backend is running.'),
    });
  }

  private loadYear(): void {
    this.errorMsg.set(null);
    this.service.getYear(this.year(), this.todayISO).subscribe({
      next: (d) => this.data.set(d),
      error: () => this.errorMsg.set('Could not reach the backend at /api.'),
    });
  }
}
