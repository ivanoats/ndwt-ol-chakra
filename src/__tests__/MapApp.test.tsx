import { afterEach, describe, expect, it, vi } from 'vitest';

import { cleanup, render, screen } from '@testing-library/react';

import { coordinates, FacilitySet, type Site, siteId } from '../domain';

vi.mock('../components/map', () => ({
  default: () => null,
}));

vi.mock('next/dynamic', () => ({
  default: () => () => null,
}));

import MapApp from '../components/MapApp';
import { useSelectedSite } from '../store/selected-site';

const fakeSites: readonly Site[] = [
  {
    id: siteId('test'),
    name: 'Test Site',
    slug: 'test-site',
    riverSegment: '',
    riverName: 'Columbia',
    riverMile: 0,
    bank: '',
    coordinates: coordinates(0, 0),
    facilities: FacilitySet.empty(),
  },
];

// jsdom makes location.replace non-configurable. Shadow only location
// so history changes are still reflected in the URL during the test.
function openDeepLink(slug: string) {
  window.history.replaceState(null, '', '/?site=' + slug);
  const replace = vi.fn();
  const realWindow = window;
  vi.stubGlobal(
    'window',
    Object.create(realWindow, {
      location: { get: () => ({ ...realWindow.location, replace }) },
    })
  );
  render(<MapApp sites={fakeSites} />);
  return replace;
}

describe('<MapApp />', () => {
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    useSelectedSite.getState().close();
    window.history.replaceState(null, '', '/');
  });

  it('redirects the disputed Bonneville deep link to the portage guide', () => {
    const replace = openDeepLink('bonneville-washington-shore');
    expect(replace).toHaveBeenCalledExactlyOnceWith(
      '/river-navigation/portage-guide/#bonneville-dam'
    );
    expect(useSelectedSite.getState().selectedSite).toBeNull();
  });

  it('selects an ordinary site deep link without navigating', () => {
    const replace = openDeepLink('test-site');
    expect(replace).not.toHaveBeenCalled();
    expect(useSelectedSite.getState().selectedSite).toBe(fakeSites[0]);
    expect(window.location.search).toBe('?site=test-site');
  });

  it('renders the panel mount point and theme toggle without throwing', () => {
    render(<MapApp sites={fakeSites} />);
    // The site info panel is always mounted (Ark UI semantics) so we
    // can use it as a smoke marker that the component tree rendered.
    expect(screen.getByTestId('site-info-panel')).toBeInTheDocument();
    // Theme toggle button is in the tree too.
    expect(
      screen.getByRole('button', { name: /Activate (light|dark) mode/ })
    ).toBeInTheDocument();
  });
});
