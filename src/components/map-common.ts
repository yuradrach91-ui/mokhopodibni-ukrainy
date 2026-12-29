// Спільне для карти виду й загальної карти.
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import './map-common.css';

export const esc = (v: unknown) => String(v ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

export function createMap(el: HTMLElement) {
  const map = L.map(el, { scrollWheelZoom: false, zoomSnap: 0.25, preferCanvas: true }).setView([48.6, 31.2], 6);
  map.createPane('points').style.zIndex = '450'; // точки над заливкою областей

  // Масштаб коліщатком миші лише з Shift (або Ctrl), щоб звичайне прокручування сторінки не чіпляло карту.
  const hint = L.DomUtil.create('div', 'wheel-hint', el);
  hint.textContent = 'Щоб змінити масштаб, утримуйте Shift і прокручуйте коліщатко';
  let hintTimer = 0;
  el.addEventListener('wheel', (e) => {
    // Довгий список у спливному вікні прокручується звичайно.
    if ((e.target as HTMLElement).closest('.leaflet-popup')) return;
    if (e.shiftKey || e.ctrlKey || e.metaKey) {
      e.preventDefault();
      const delta = (e.deltaY || e.deltaX) > 0 ? -0.75 : 0.75;
      map.setZoomAround(map.mouseEventToContainerPoint(e as unknown as MouseEvent), map.getZoom() + delta);
      hint.classList.remove('show');
    } else {
      hint.classList.add('show');
      clearTimeout(hintTimer);
      hintTimer = window.setTimeout(() => hint.classList.remove('show'), 1500);
    }
  }, { passive: false });
  const base = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18, opacity: 0.55, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  }).addTo(map);
  return { map, base };
}
