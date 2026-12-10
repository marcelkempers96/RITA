-- Marcel Kempers becomes programme lead; Gideon Ndubuisi and Elvis Korku Avenyo become contributors.
-- Run once in the Supabase SQL Editor, then press "Publish website" in the Studio.

update public.content
set data = data || '{"group": "contributor", "role": "Contributor"}'::jsonb
where collection = 'people' and slug in ('gideon-ndubuisi', 'elvis-korku-avenyo');

update public.content
set data = data || jsonb_build_object(
  'group', 'lead',
  'role', 'Programme lead',
  'bio', 'Marcel Kempers is RITA’s programme lead and runs the RITA website. His research looks at e-mobility and informal transport work in African cities, including electric motorcycle taxis (boda bodas) in Nairobi. MSc, Delft University of Technology.'
)
where collection = 'people' and slug = 'marcel-kempers';

-- All four programmes are led by Marcel.
update public.content
set data = jsonb_set(data, '{lead}', '"marcel-kempers"')
where collection = 'programmes';

update public.content
set data = jsonb_set(data, '{about}', to_jsonb('Meet the team, hear what RITA will work on first, and put your questions to the team.'::text))
where collection = 'events' and slug = 'launch-rita-and-the-policy-insights-series';

-- Check
select collection, slug, data->>'group' as "group", data->>'role' as role, data->>'lead' as lead
from public.content
where collection in ('people', 'programmes')
order by collection, slug;
