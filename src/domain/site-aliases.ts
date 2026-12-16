// Retired NDWT records remain addressable without creating extra waypoints.
const aliases = [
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
