// Retired NDWT records remain addressable without creating extra waypoints.
export const disputedShore = 'bonneville-washington-shore';
export const portageGuide = '/river-navigation/portage-guide/';

const aliases = [
  {
    name: 'Granite Point',
    slug: 'granite-point-mile-113-1639845900-30',
    legacyId: '182',
    target: 'granite-point',
  },
  {
    name: 'Granite Point',
    slug: 'granite-point-mile-113-1639845887-25',
    target: 'granite-point',
  },
  {
    name: 'North Lewiston Ramp',
    slug: 'north-lewiston-ramp',
    legacyId: '11',
    target: 'steelhead-park',
  },
  {
    name: 'Clearwater Ramp',
    slug: 'clearwater-ramp',
    legacyId: '12',
    target: 'steelhead-park',
  },
];

export const aliasesFor = (slug: string) =>
  aliases.filter((alias) => alias.target === slug);

export const canonicalSlug = (slug: string) =>
  aliases.find((alias) => alias.slug === slug)?.target ?? slug;
