-- Supabase Forum - schema untuk aplikasi forum deteksi toxic comment
-- Jalankan file ini di Supabase Dashboard project Forum
-- SQL Editor - New query - paste - Run
-- Project: pbpzcpvwlruekdnaqyho.supabase.co

create table if not exists public.forum_posts (
  id uuid primary key default gen_random_uuid(),
  author text not null default 'Anonim',
  title text,
  body text not null,
  is_toxic boolean not null default false,
  toxic_score numeric not null default 0,
  created_at timestamptz not null default now()
);

create table if not exists public.forum_comments (
  id uuid primary key default gen_random_uuid(),
  post_id uuid not null references public.forum_posts(id) on delete cascade,
  author text not null default 'Anonim',
  text text not null,
  is_toxic boolean not null default false,
  toxic_score numeric not null default 0,
  created_at timestamptz not null default now()
);

create index if not exists forum_comments_post_id_idx on public.forum_comments(post_id);
create index if not exists forum_posts_created_at_idx on public.forum_posts(created_at desc);
create index if not exists forum_comments_created_at_idx on public.forum_comments(created_at desc);

alter table public.forum_posts enable row level security;
alter table public.forum_comments enable row level security;

grant usage on schema public to anon, authenticated;
grant select, insert, update, delete on public.forum_posts, public.forum_comments to anon, authenticated;

drop policy if exists "forum_posts_read" on public.forum_posts;
create policy "forum_posts_read" on public.forum_posts for select to anon, authenticated using (true);

drop policy if exists "forum_posts_insert" on public.forum_posts;
create policy "forum_posts_insert" on public.forum_posts for insert to anon, authenticated with check (true);

drop policy if exists "forum_posts_update" on public.forum_posts;
create policy "forum_posts_update" on public.forum_posts for update to anon, authenticated using (true) with check (true);

drop policy if exists "forum_posts_delete" on public.forum_posts;
create policy "forum_posts_delete" on public.forum_posts for delete to anon, authenticated using (true);

drop policy if exists "forum_comments_read" on public.forum_comments;
create policy "forum_comments_read" on public.forum_comments for select to anon, authenticated using (true);

drop policy if exists "forum_comments_insert" on public.forum_comments;
create policy "forum_comments_insert" on public.forum_comments for insert to anon, authenticated with check (true);

drop policy if exists "forum_comments_update" on public.forum_comments;
create policy "forum_comments_update" on public.forum_comments for update to anon, authenticated using (true) with check (true);

drop policy if exists "forum_comments_delete" on public.forum_comments;
create policy "forum_comments_delete" on public.forum_comments for delete to anon, authenticated using (true);
