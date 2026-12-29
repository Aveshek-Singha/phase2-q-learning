begin;
set local role service_role;

-- Simulate a request that timed out, was deleted, then reached Postgres.
select public.delete_capture('00000000-0000-4000-8000-000000000001');
insert into public.captured_items
  (id, text, page_title, page_url, source, captured_at)
values
  ('00000000-0000-4000-8000-000000000001', 'late', 'Fixture',
   'https://example.org/', 'selection', now())
on conflict (id) do update set text = excluded.text;

-- A normal capture must still insert, replay and delete.
insert into public.captured_items
  (id, text, page_title, page_url, source, captured_at)
values
  ('00000000-0000-4000-8000-000000000002', 'before', 'Fixture',
   'https://example.org/', 'selection', now());
insert into public.captured_items
  (id, text, page_title, page_url, source, captured_at)
values
  ('00000000-0000-4000-8000-000000000002', 'after', 'Fixture',
   'https://example.org/', 'selection', now())
on conflict (id) do update set text = excluded.text;

do $$
begin
  if exists (select 1 from public.captured_items
             where id = '00000000-0000-4000-8000-000000000001') then
    raise exception 'Late upsert resurrected a deleted capture';
  end if;
  if not exists (select 1 from public.captured_items
                 where id = '00000000-0000-4000-8000-000000000002'
                   and text = 'after') then
    raise exception 'Normal upsert did not update the row';
  end if;
end;
$$;

select public.delete_capture('00000000-0000-4000-8000-000000000002');
select public.delete_capture('00000000-0000-4000-8000-000000000002');
do $$
begin
  if exists (select 1 from public.captured_items
             where id = '00000000-0000-4000-8000-000000000002') then
    raise exception 'Repeated delete left the row in place';
  end if;
end;
$$;

rollback;
