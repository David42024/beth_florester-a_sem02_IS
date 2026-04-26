import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'soles',
  standalone: false   // <-- IMPORTANTE
})
export class SolesPipe implements PipeTransform {
  transform(value: number): string {
    if (value == null) return '';
    return `S/ ${value.toFixed(2)}`;
  }
}