create table public.captured_items (
  id uuid primary key,
  text text not null,
  page_title text not null,
  page_url text not null,
  source text not null,
  captured_at timestamptz not null,
  mirrored_at timestamptz not null default now()
);
alter table public.captured_items enable row level security;
grant select, insert, update, delete on public.captured_items to service_role;
