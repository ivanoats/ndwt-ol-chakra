import type { Map } from 'ol';
import Overlay from 'ol/Overlay';
import { fromLonLat } from 'ol/proj';
import { css } from 'styled-system/css';

import data from './nearby-services.json';

export const SERVICE_AREAS = [
  { id: 'services', city: 'Hood River', launch: 'hood-river-marina' },
  { id: 'lewiston', city: 'Lewiston', launch: 'steelhead-park' },
  { id: 'clarkston', city: 'Clarkston', launch: 'greenbelt-ramp' },
] as const;

export type ServiceArea = (typeof SERVICE_AREAS)[number];

export const servicesFor = (launch: ServiceArea['launch']) =>
  data.features.filter(({ properties }) => properties.launch === launch);

const linkClass = css({
  display: 'block',
  backgroundColor: 'bg.default',
  color: 'fg.default',
  border: '2px solid',
  borderColor: 'blue.8',
  borderRadius: 'md',
  paddingInline: '1.5',
  fontSize: 'xs',
  fontWeight: 'semibold',
  textDecoration: 'underline',
  whiteSpace: 'nowrap',
});

type ServiceMap = Pick<Map, 'getView' | 'addOverlay' | 'removeOverlay'>;

export function addServiceMarkers(
  map: ServiceMap,
  launch: ServiceArea['launch']
) {
  const markers = servicesFor(launch).map(({ geometry, properties }) => {
    const link = document.createElement('a');
    link.href = properties.website;
    link.textContent = properties.category;
    link.title = `${properties.name}, ${properties.address}`;
    link.setAttribute('aria-label', `${properties.category}: ${link.title}`);
    link.className = linkClass;
    const marker = new Overlay({
      element: link,
      // Keep the southern label below its point in close pairs.
      positioning:
        properties.category === 'Restaurant' ||
        (launch === 'steelhead-park' && properties.category === 'Lodging')
          ? 'top-center'
          : 'bottom-center',
      position: fromLonLat(geometry.coordinates),
    });
    map.addOverlay(marker);
    return marker;
  });

  const view = map.getView();
  const syncVisibility = () => {
    for (const marker of markers) {
      const element = marker.getElement();
      if (element)
        element.style.display = (view.getZoom() ?? 0) >= 13 ? '' : 'none';
    }
  };
  syncVisibility();
  view.on('change:resolution', syncVisibility);
  return () => {
    view.un('change:resolution', syncVisibility);
    for (const marker of markers) map.removeOverlay(marker);
  };
}
