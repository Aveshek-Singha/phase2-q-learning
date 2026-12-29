begin;

create table if not exists public.capture_lifecycle (
  id uuid primary key,
  is_deleted boolean not null
);
alter table public.capture_lifecycle enable row level security;
revoke all on public.capture_lifecycle from anon, authenticated;
grant select, insert, update on public.capture_lifecycle to service_role;

-- Both paths acquire the same row lock before touching captured_items.
create or replace function public.guard_capture_insert()
returns trigger
language plpgsql
security invoker
set search_path = ''
as $$
declare
  deleted boolean;
begin
  insert into public.capture_lifecycle as lifecycle (id, is_deleted)
  values (new.id, false)
  on conflict (id) do update set is_deleted = lifecycle.is_deleted
  returning is_deleted into deleted;

  if deleted then
    return null;
  end if;
  return new;
end;
$$;

drop trigger if exists guard_capture_insert on public.captured_items;
create trigger guard_capture_insert
before insert on public.captured_items
for each row execute function public.guard_capture_insert();

create or replace function public.delete_capture(capture_id uuid)
returns void
language plpgsql
security invoker
set search_path = ''
as $$
begin
  insert into public.capture_lifecycle (id, is_deleted)
  values (capture_id, true)
  on conflict (id) do update set is_deleted = true;

  delete from public.captured_items where id = capture_id;
end;
$$;

revoke execute on function public.guard_capture_insert() from public, anon, authenticated;
revoke execute on function public.delete_capture(uuid) from public, anon, authenticated;
grant execute on function public.guard_capture_insert() to service_role;
grant execute on function public.delete_capture(uuid) to service_role;

notify pgrst, 'reload schema';

commit;
