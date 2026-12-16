import type { Map } from 'ol';
import Overlay from 'ol/Overlay';
import { fromLonLat } from 'ol/proj';
import { css } from 'styled-system/css';

import data from './hood-river-services.json';

export const services = data.features;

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

export function addServiceMarkers(map: ServiceMap) {
  const markers = services.map(({ geometry, properties }) => {
    const link = document.createElement('a');
    link.href = properties.website;
    link.textContent = properties.category;
    link.title = `${properties.name}, ${properties.address}`;
    link.setAttribute('aria-label', `${properties.category}: ${link.title}`);
    link.className = linkClass;
    const marker = new Overlay({
      element: link,
      positioning: 'bottom-center',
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
