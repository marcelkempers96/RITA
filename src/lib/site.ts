// Site-wide constants. Domain: ritafrica.org (registered Dec 2026 in Cloudflare).
export const SITE = {
  name: 'RITA',
  fullName: 'Research Institute for Transitions in Africa',
  title: 'RITA, Research Institute for Transitions in Africa',
  motto: 'Research. Policy. Transformation.',
  description:
    'Africa-led research on how the continent can industrialise through the green transition: minerals, energy, firms and the policies that connect them.',
  domain: 'ritafrica.org',
  bases: ['Johannesburg', 'Delft'],
  registrationNo: '[TBC]',
  year: 2026,
  social: {
    linkedin: '', // [TBC] reserve handles (ASSETS-CHECKLIST §8)
    x: '',
    youtube: '',
  },
};

export const INBOX = {
  general: 'info@ritafrica.org',
  media: 'press@ritafrica.org',
  policy: 'policy@ritafrica.org',
  partnerships: 'partners@ritafrica.org',
  fellowship: 'fellows@ritafrica.org',
  events: 'events@ritafrica.org',
  editor: 'editor@ritafrica.org',
  jobs: 'jobs@ritafrica.org',
  privacy: 'privacy@ritafrica.org',
  access: 'access@ritafrica.org',
  website: 'web@ritafrica.org',
} as const;

export const NAV = [
  { href: '/research', label: 'Research', children: [
    { href: '/research', label: 'Research library' },
    { href: '/research/green-industrialisation', label: '01 Green industrialisation & policy' },
    { href: '/research/transition-minerals', label: '02 Transition minerals & value chains' },
    { href: '/research/energy-and-industry', label: '03 Energy & industry' },
    { href: '/research/innovation-firms-work', label: '04 Innovation, firms & work' },
    { href: '/research/white-papers', label: 'White papers & studies' },
    { href: '/research/projects', label: 'Projects' },
  ] },
  { href: '/policy', label: 'Policy', children: [
    { href: '/policy', label: 'Policy & advisory' },
    { href: '/policy/briefs', label: 'Policy briefs' },
  ] },
  { href: '/insights', label: 'Insights', children: [
    { href: '/insights', label: 'Policy Insights' },
    { href: '/conference', label: 'Conference 2028' },
    { href: '/insights/op-eds', label: 'Op-eds' },
    { href: '/insights/events', label: 'Events' },
    { href: '/insights/newsletter', label: 'Newsletter archive' },
  ] },
  { href: '/fellows', label: 'Fellows', children: [
    { href: '/fellows', label: 'Fellows & people' },
    { href: '/fellows/fellowship', label: 'RITA Fellowship' },
  ] },
  { href: '/about', label: 'About', children: [
    { href: '/about', label: 'About RITA' },
    { href: '/about/partners', label: 'Partners & funders' },
    { href: '/about/opportunities', label: 'Opportunities' },
    { href: '/about/media', label: 'Media' },
    { href: '/contact', label: 'Contact' },
  ] },
];

export const FOOTER = [
  { title: 'Work', links: [['/research', 'Research'], ['/research/white-papers', 'White papers'], ['/policy', 'Policy'], ['/insights', 'Insights'], ['/research/projects', 'Projects']] },
  { title: 'Institute', links: [['/fellows', 'Fellows'], ['/about', 'About'], ['/about/opportunities', 'Opportunities'], ['/about/media', 'Media']] },
  { title: 'Contribute', links: [['/conference', 'Conference 2028'], ['/submit', 'Submit an article'], ['/contact', 'Contact us'], ['/subscribe', 'Newsletter']] },
] as const;

export const LEGAL = [
  ['/privacy', 'Privacy'], ['/cookies', 'Cookies'], ['/terms', 'Terms'], ['/accessibility', 'Accessibility'], ['/sitemap', 'Sitemap'],
] as const;
