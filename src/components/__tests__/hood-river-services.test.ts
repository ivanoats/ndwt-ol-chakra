import { type Overlay, View } from 'ol';
import { expect, it, vi } from 'vitest';

import { addServiceMarkers } from '../hood-river-services';

it('shows links at zoom 13 and stops updating them after removal', () => {
  const view = new View({ center: [0, 0], zoom: 12 });
  const markers: Overlay[] = [];
  const removeOverlay = vi.fn((marker: Overlay) => marker);
  const cleanup = addServiceMarkers({
    getView: () => view,
    addOverlay: (marker) => markers.push(marker),
    removeOverlay,
  });

  expect(markers).toHaveLength(4);
  const links = markers.map((marker) => marker.getElement());
  for (const link of links) expect(link?.style.display).toBe('none');

  view.setZoom(13);
  for (const link of links) expect(link?.style.display).toBe('');
  expect(links.map((link) => link?.textContent)).toEqual(
    expect.arrayContaining(['Lodging', 'Museum', 'Groceries', 'Paddling gear'])
  );

  cleanup();
  for (const marker of markers)
    expect(removeOverlay).toHaveBeenCalledWith(marker);
  view.setZoom(12);
  for (const link of links) expect(link?.style.display).toBe('');
});
