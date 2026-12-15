// Fields the admin editor shows for each content collection. Mirrors src/content.config.ts:
// keep the two in step when a field is added there. Fields not listed here are kept untouched on save.
// Types: text, long (short paragraph), md (Markdown body), num, bool, enum, list (one item per line),
// people (pick from people on the site), image (upload), recs (recommendation + why), links (title + link + note),
// obj (sub-fields).

const CODES = ['IND', 'MIN', 'EN', 'INN'];
const PROGRAMME_HELP = 'IND = Green industrialisation, MIN = Transition minerals, EN = Energy and industry, INN = Innovation, firms and work';

const seo = [
  { k: 'status', label: 'Visibility', type: 'enum', options: ['published', 'draft'], help: 'Draft hides it from the website.' },
  { k: 'seoTitle', label: 'Search title (optional)', type: 'text', help: 'Shown in Google and browser tabs. Leave empty to use the title.', group: 'seo' },
  { k: 'seoDescription', label: 'Search description (optional)', type: 'long', help: 'One or two sentences for Google results and link previews.', group: 'seo' },
  { k: 'socialImage', label: 'Link preview image (optional)', type: 'image', help: 'Shown when the page is shared on LinkedIn, WhatsApp etc.', group: 'seo' },
];

export const COLLECTIONS = {
  insights: {
    label: 'Policy Insights', url: (s) => `/insights/${s}/`, sort: 'number',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'number', label: 'Number', type: 'num', req: true, help: 'Policy Insight No.' },
      { k: 'year', label: 'Year', type: 'num', req: true },
      { k: 'date', label: 'Date', type: 'text', help: 'YYYY-MM-DD' },
      { k: 'programme', label: 'Programme', type: 'enum', options: CODES, req: true, help: PROGRAMME_HELP },
      { k: 'series', label: 'Series', type: 'text' },
      { k: 'part', label: 'Part', type: 'num' },
      { k: 'of', label: 'Of (parts in series)', type: 'num' },
      { k: 'authors', label: 'Authors', type: 'people' },
      { k: 'byline', label: 'Byline (authors not on the site)', type: 'text' },
      { k: 'topics', label: 'Topics / keywords', type: 'list' },
      { k: 'heroImage', label: 'Header image', type: 'image' },
      { k: 'pullQuote', label: 'Pull quote', type: 'long' },
      { k: 'body', label: 'Text', type: 'md' },
      { k: 'originalUrl', label: 'Original post (LinkedIn URL)', type: 'text' },
      ...seo,
    ],
  },
  opeds: {
    label: 'Blogs & op-eds', url: (s) => `/insights/op-eds/${s}/`, sort: 'date',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'kind', label: 'Type', type: 'enum', options: ['research-blog', 'op-ed', 'policy-brief'], req: true },
      { k: 'date', label: 'Date', type: 'text', req: true, help: 'YYYY-MM' },
      { k: 'authors', label: 'Authors (surnames or names)', type: 'list', req: true },
      { k: 'outlet', label: 'Published in (outlet)', type: 'text', req: true, help: 'e.g. The Conversation, or RITA for our own blog' },
      { k: 'outletUrl', label: 'Link to the original', type: 'text' },
      { k: 'programme', label: 'Programme', type: 'enum', options: ['', ...CODES], help: PROGRAMME_HELP },
      { k: 'summary', label: 'Summary', type: 'long' },
      { k: 'image', label: 'Image', type: 'image' },
      { k: 'imageAlt', label: 'Image description (for screen readers)', type: 'text' },
      { k: 'imageCredit', label: 'Image credit', type: 'text' },
      { k: 'keyPoints', label: 'Key points', type: 'list' },
      { k: 'body', label: 'Text (our own blogs)', type: 'md' },
      { k: 'sources', label: 'Sources', type: 'list' },
      { k: 'note', label: 'Note', type: 'long' },
      ...seo,
    ],
  },
  publications: {
    label: 'Publications', url: (s) => `/research/publications/${s}/`, sort: 'year',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'type', label: 'Type', type: 'enum', options: ['journal', 'report', 'working-paper', 'policy-paper', 'book-chapter', 'background-paper', 'thesis'], req: true },
      { k: 'authors', label: 'Authors (in order)', type: 'list', req: true },
      { k: 'authorOrderConfirmed', label: 'Author order checked', type: 'bool' },
      { k: 'publisher', label: 'Journal / publisher', type: 'text', req: true },
      { k: 'year', label: 'Year', type: 'num', nullable: true, req: true },
      { k: 'programmes', label: 'Programmes', type: 'list', options: CODES, help: PROGRAMME_HELP },
      { k: 'doi', label: 'DOI', type: 'text' },
      { k: 'externalUrl', label: 'Link', type: 'text' },
      { k: 'pdf', label: 'PDF link', type: 'text' },
      { k: 'summary', label: 'Summary', type: 'long' },
      { k: 'whyItMatters', label: 'Why it matters', type: 'long' },
      { k: 'methods', label: 'Methods', type: 'long' },
      { k: 'keyFindings', label: 'Key findings', type: 'list' },
      { k: 'regions', label: 'Regions / countries', type: 'list' },
      { k: 'heroImage', label: 'Header image', type: 'image' },
      { k: 'featured', label: 'Featured', type: 'bool' },
      { k: 'archive', label: 'Archive (older work)', type: 'bool' },
      { k: 'award', label: 'Award', type: 'text' },
      { k: 'sources', label: 'Sources', type: 'list' },
      { k: 'note', label: 'Note', type: 'long' },
      ...seo,
    ],
  },
  briefs: {
    label: 'Policy briefs', url: (s) => `/policy/briefs/${s}/`, sort: 'number',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'number', label: 'Number', type: 'num', req: true },
      { k: 'programme', label: 'Programme', type: 'enum', options: CODES, req: true, help: PROGRAMME_HELP },
      { k: 'authors', label: 'Authors', type: 'list', req: true },
      { k: 'date', label: 'Date', type: 'text', help: 'YYYY-MM' },
      { k: 'issue', label: 'The issue', type: 'long' },
      { k: 'evidence', label: 'The evidence', type: 'long' },
      { k: 'recommendations', label: 'Recommendations', type: 'recs' },
      { k: 'pdf', label: 'PDF link', type: 'text' },
      { k: 'basedOn', label: 'Based on (publication IDs)', type: 'list' },
      { k: 'sources', label: 'Sources', type: 'list' },
      { k: 'notes', label: 'Internal notes (not shown)', type: 'long' },
      ...seo,
    ],
  },
  studies: {
    label: 'White papers & studies', url: (s) => `/research/white-papers/${s}/`, sort: 'number',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'number', label: 'Number', type: 'num', req: true, help: 'RITA White Paper No.' },
      { k: 'kind', label: 'Type', type: 'enum', options: ['white-paper', 'study'], req: true },
      { k: 'programme', label: 'Programme', type: 'enum', options: CODES, req: true, help: PROGRAMME_HELP },
      { k: 'authors', label: 'Authors', type: 'people', req: true },
      { k: 'byline', label: 'Co-authors not on the site', type: 'text' },
      { k: 'date', label: 'Date', type: 'text', req: true, help: 'YYYY-MM' },
      { k: 'abstract', label: 'Abstract', type: 'long', req: true },
      { k: 'keyFindings', label: 'Key findings', type: 'list' },
      { k: 'keywords', label: 'Keywords', type: 'list' },
      { k: 'body', label: 'Full text', type: 'md', req: true, help: '## for section headings, a blank line between paragraphs.' },
      { k: 'references', label: 'References (one per line)', type: 'list' },
      { k: 'basedOn', label: 'Based on (publication IDs)', type: 'list' },
      { k: 'pdf', label: 'PDF link (optional)', type: 'text', help: 'Leave empty: readers can save the page as a PDF.' },
      ...seo,
    ],
  },
  people: {
    label: 'People', url: (s) => `/fellows/${s}/`, sort: 'name',
    fields: [
      { k: 'name', label: 'Name', type: 'text', req: true },
      { k: 'group', label: 'Group', type: 'enum', options: ['lead', 'fellow', 'associate', 'contributor', 'staff', 'alumni'], req: true },
      { k: 'role', label: 'Role', type: 'text', req: true },
      { k: 'base', label: 'Based in', type: 'text', req: true },
      { k: 'focus', label: 'Focus (one line)', type: 'text', req: true },
      { k: 'bio', label: 'Biography', type: 'md', req: true },
      { k: 'bioTbc', label: 'Biography still to be confirmed', type: 'bool' },
      { k: 'portrait', label: 'Portrait', type: 'image' },
      { k: 'programmes', label: 'Programmes', type: 'list', options: CODES, help: PROGRAMME_HELP },
      { k: 'focusTags', label: 'Focus tags', type: 'list' },
      { k: 'expertise', label: 'Expertise', type: 'list' },
      { k: 'awards', label: 'Awards', type: 'list' },
      { k: 'links', label: 'Links', type: 'obj', sub: [
        { k: 'email', label: 'Email', type: 'text' }, { k: 'linkedin', label: 'LinkedIn', type: 'text' },
        { k: 'scholar', label: 'Google Scholar', type: 'text' }, { k: 'orcid', label: 'ORCID', type: 'text' }, { k: 'researchgate', label: 'ResearchGate', type: 'text' }, { k: 'site', label: 'Website', type: 'text' }] },
      { k: 'highlights', label: 'Highlights (main papers)', type: 'links' },
      { k: 'authorKey', label: 'Surname as used in author lists', type: 'text', req: true },
      { k: 'consentToList', label: 'Agreed to be listed on the site', type: 'bool', req: true },
      ...seo,
    ],
  },
  projects: {
    label: 'Projects', url: (s) => `/research/projects/${s}/`, sort: 'startYear',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'projectStatus', label: 'Status', type: 'enum', options: ['ongoing', 'completed'], req: true },
      { k: 'funder', label: 'Funder / commissioner', type: 'text', req: true },
      { k: 'startYear', label: 'Start year', type: 'num' },
      { k: 'endYear', label: 'End year', type: 'num' },
      { k: 'period', label: 'Period (as shown)', type: 'text' },
      { k: 'programme', label: 'Programme', type: 'enum', options: ['', ...CODES], help: PROGRAMME_HELP },
      { k: 'summary', label: 'Summary', type: 'long', req: true },
      { k: 'description', label: 'Description', type: 'md' },
      { k: 'ritaRole', label: 'RITA’s role', type: 'long' },
      { k: 'team', label: 'RITA team', type: 'people' },
      { k: 'externalTeam', label: 'Other team members', type: 'list' },
      { k: 'partners', label: 'Partners', type: 'list' },
      { k: 'outputs', label: 'Outputs', type: 'list' },
      { k: 'budget', label: 'Budget', type: 'text' },
      { k: 'preRita', label: 'Done before RITA was founded', type: 'bool' },
      { k: 'photo', label: 'Photo slot', type: 'text', help: 'Name of a stock photo slot. Leave as is unless Marcel says otherwise.' },
      { k: 'sources', label: 'Sources', type: 'list' },
      ...seo,
    ],
  },
  events: {
    label: 'Events', url: (s) => `/insights/events/${s}/`, sort: 'datetime',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'eventType', label: 'Type', type: 'text', req: true, help: 'e.g. Webinar, Launch, Workshop' },
      { k: 'format', label: 'Format', type: 'enum', options: ['online', 'in-person', 'hybrid'], req: true },
      { k: 'datetime', label: 'Date and time', type: 'text', help: 'YYYY-MM-DDTHH:MM (local time of the timezone below). Empty = date to be confirmed.' },
      { k: 'timezone', label: 'Timezone', type: 'text', help: 'e.g. Africa/Johannesburg, Europe/Amsterdam' },
      { k: 'durationMinutes', label: 'Duration (minutes)', type: 'num' },
      { k: 'venue', label: 'Venue', type: 'text' },
      { k: 'language', label: 'Language', type: 'text' },
      { k: 'about', label: 'About', type: 'md', req: true },
      { k: 'speakers', label: 'Speakers (on the site)', type: 'people' },
      { k: 'speakersTbc', label: 'Other speakers', type: 'list' },
      { k: 'registrationOpen', label: 'Registration open', type: 'bool' },
      { k: 'capacity', label: 'Capacity', type: 'num' },
      { k: 'recordingUrl', label: 'Recording link', type: 'text' },
      { k: 'slidesUrl', label: 'Slides link', type: 'text' },
      { k: 'programme', label: 'Programme', type: 'enum', options: ['', ...CODES], help: PROGRAMME_HELP },
      ...seo,
    ],
  },
  jobs: {
    label: 'Calls & opportunities', url: (s) => `/about/opportunities/${s}/`, sort: 'deadline',
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'jobType', label: 'Type', type: 'text', req: true, help: 'e.g. Call for abstracts, Fellowship, Job' },
      { k: 'location', label: 'Location', type: 'text', req: true },
      { k: 'deadline', label: 'Deadline', type: 'text', req: true, help: 'YYYY-MM-DD' },
      { k: 'summary', label: 'Summary', type: 'long', req: true },
      { k: 'body', label: 'Full text', type: 'md' },
      { k: 'applyUrl', label: 'Apply link', type: 'text' },
      { k: 'applyEmail', label: 'Apply by email', type: 'text' },
      { k: 'reportsTo', label: 'Reports to', type: 'text' },
      { k: 'programme', label: 'Programme', type: 'enum', options: ['', ...CODES], help: PROGRAMME_HELP },
      ...seo,
    ],
  },
  partners: {
    label: 'Partners', url: () => '/about/partners/', sort: 'order',
    fields: [
      { k: 'name', label: 'Name', type: 'text', req: true },
      { k: 'kind', label: 'Kind', type: 'enum', options: ['funder', 'commissioner', 'academic', 'network', 'media'], req: true },
      { k: 'relationship', label: 'Work together', type: 'text', req: true },
      { k: 'url', label: 'Website', type: 'text' },
      { k: 'logo', label: 'Logo', type: 'image', keepFormat: true },
      { k: 'logoPermission', label: 'Logo permission', type: 'obj', sub: [
        { k: 'granted', label: 'Permission to show the logo', type: 'bool' }, { k: 'date', label: 'Date', type: 'text' }, { k: 'contact', label: 'Contact', type: 'text' }] },
      { k: 'trackRecord', label: 'Show in track record', type: 'bool' },
      { k: 'order', label: 'Order (lower = first)', type: 'num' },
      { k: 'status', label: 'Visibility', type: 'enum', options: ['published', 'draft'] },
    ],
  },
  programmes: {
    label: 'Programmes', url: (s) => `/research/${s}/`, sort: 'number', noCreate: true, noDelete: true,
    fields: [
      { k: 'title', label: 'Title', type: 'text', req: true },
      { k: 'short', label: 'Short description', type: 'text', req: true },
      { k: 'intro', label: 'Introduction', type: 'long', req: true },
      { k: 'keyQuestions', label: 'Key questions (exactly 3)', type: 'list', req: true, exactly: 3 },
      { k: 'featured', label: 'Featured publications (IDs)', type: 'list' },
      { k: 'lead', label: 'Lead (person ID)', type: 'text' },
      { k: 'photo', label: 'Photo slot', type: 'text', req: true },
      ...seo,
    ],
  },
};

// Fields every entry needs even when not edited (title is required by the site for all collections).
export function validate(col, data, peopleIds) {
  const spec = COLLECTIONS[col];
  const errors = [];
  if (!data || typeof data !== 'object' || Array.isArray(data)) return ['The entry is not valid.'];
  if (typeof data.title !== 'string' || !data.title.trim()) errors.push('Title is required.');
  for (const f of spec.fields) {
    const v = data[f.k];
    const empty = v === undefined || v === '' || (Array.isArray(v) && !v.length && f.req);
    if (f.req && empty && !(f.nullable && v === null)) { errors.push(`${f.label} is required.`); continue; }
    if (v === undefined || v === null) continue;
    if (f.type === 'num' && typeof v !== 'number') errors.push(`${f.label} must be a number.`);
    if (f.type === 'bool' && typeof v !== 'boolean') errors.push(`${f.label} must be yes or no.`);
    if (['text', 'long', 'md', 'image'].includes(f.type) && typeof v !== 'string') errors.push(`${f.label} must be text.`);
    if (f.type === 'enum' && !f.options.filter(Boolean).includes(v)) errors.push(`${f.label}: choose one of ${f.options.filter(Boolean).join(', ')}.`);
    if (['list', 'people'].includes(f.type)) {
      if (!Array.isArray(v) || v.some((x) => typeof x !== 'string')) errors.push(`${f.label} must be a list.`);
      else {
        if (f.options && v.some((x) => !f.options.includes(x))) errors.push(`${f.label}: use only ${f.options.join(', ')}.`);
        if (f.exactly && v.length !== f.exactly) errors.push(`${f.label}: give exactly ${f.exactly}.`);
        if (f.type === 'people' && peopleIds && v.some((x) => !peopleIds.includes(x))) errors.push(`${f.label}: unknown person.`);
      }
    }
    if (f.type === 'recs' && (!Array.isArray(v) || v.some((r) => typeof r?.text !== 'string' || typeof r?.why !== 'string'))) errors.push(`${f.label}: each needs a recommendation and a why.`);
    if (f.type === 'links' && (!Array.isArray(v) || v.some((r) => typeof r?.title !== 'string' || !r.title.trim() || (r.url !== undefined && typeof r.url !== 'string') || (r.note !== undefined && typeof r.note !== 'string')))) errors.push(`${f.label}: each needs a title.`);
    if (f.type === 'obj' && (typeof v !== 'object' || Array.isArray(v))) errors.push(`${f.label} is not valid.`);
  }
  if (col === 'programmes' && data.lead && peopleIds && !peopleIds.includes(data.lead)) errors.push('Lead: unknown person ID.');
  if (col === 'partners' && typeof data.logoPermission?.granted !== 'boolean') errors.push('Logo permission: say yes or no.');
  return errors;
}

// The editor gets labels, fields and URL patterns (functions are sent as a pattern with {slug}).
export function publicSchema() {
  return Object.fromEntries(Object.entries(COLLECTIONS).map(([k, c]) => [k, { label: c.label, url: c.url('{slug}'), sort: c.sort, noCreate: !!c.noCreate, noDelete: !!c.noDelete, fields: c.fields }]));
}
