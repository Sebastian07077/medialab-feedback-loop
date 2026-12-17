-- AI Media Lab: performance feedback loop schema (PostgreSQL 15+ / Supabase)
-- Apply:  psql "$DATABASE_URL" -f sql/schema.sql      (idempotent)
create extension if not exists pgcrypto;

create table if not exists accounts (
  id            serial primary key,
  platform      text not null check (platform in ('instagram','tiktok','youtube','facebook')),
  handle        text not null,
  platform_user_id text,
  created_at    timestamptz not null default now(),
  unique (platform, handle)
);

-- One row per ORIGINAL video. content_id is ours (ML-0001) and survives cross-posting.
create table if not exists content (
  content_id        text primary key,
  account_id        int references accounts(id),
  series            text,
  concept           text,
  hook              text,            -- on-screen / spoken first line
  hook_style        text,            -- e.g. 'absurd_rule', 'question', 'cold_open'
  mechanism         text,            -- entertainment mechanism, e.g. 'escalation_twist'
  script            text,
  duration_s        numeric,
  visual_style      text,
  narration         text,            -- voice id / style
  audio             text,
  production_method text,            -- e.g. 'blender_kokoro_v1'
  assets            jsonb default '[]',
  allocation        text check (allocation in ('proven','adaptation','experiment')),
  hypothesis        text,
  intended_response text,
  branding          jsonb default '{}',
  cost_usd          numeric default 0,
  human_minutes     numeric default 0,
  qc_score          numeric,         -- pre-publish quality score (0-10)
  caption_planned   text,
  story             jsonb,           -- full story JSON from the pipeline
  status            text not null default 'draft'
                    check (status in ('draft','approved','published','archived')),
  created_at        timestamptz not null default now()
);
create sequence if not exists content_seq;

create table if not exists posts (
  id                 serial primary key,
  content_id         text references content(content_id),
  account_id         int not null references accounts(id),
  platform           text not null,
  platform_post_id   text not null,
  permalink          text,
  caption            text,
  media_type         text,
  media_product_type text,
  published_at       timestamptz not null,
  is_trial           boolean default false,
  discovered_at      timestamptz not null default now(),
  unique (platform, platform_post_id)
);

-- Scheduled analytics checkpoints, created automatically when a post is discovered.
create table if not exists collection_jobs (
  id           serial primary key,
  post_id      int not null references posts(id) on delete cascade,
  checkpoint   text not null check (checkpoint in ('1h','6h','24h','48h','72h','7d','30d')),
  due_at       timestamptz not null,
  status       text not null default 'pending' check (status in ('pending','done','failed','missed')),
  attempts     int not null default 0,
  last_error   text,
  completed_at timestamptz,
  unique (post_id, checkpoint)
);
create index if not exists collection_jobs_due on collection_jobs (status, due_at);

-- Timestamped, append-only metric snapshots. NULL = not returned by the API (see unavailable).
create table if not exists metric_snapshots (
  id                 bigserial primary key,
  post_id            int not null references posts(id) on delete cascade,
  checkpoint         text,               -- null for ad-hoc pulls
  collected_at       timestamptz not null default now(),
  age_hours          numeric not null,   -- actual age when collected (jobs can run late)
  views              bigint,
  reach              bigint,
  likes              bigint,
  comments           bigint,
  shares             bigint,
  saved              bigint,
  reposts            bigint,
  total_interactions bigint,
  avg_watch_time_ms  numeric,
  total_watch_time_ms numeric,
  skip_rate          numeric,            -- % of views that skipped in first 3 s
  unavailable        text[] not null default '{}',
  raw                jsonb
);
create index if not exists metric_snapshots_post on metric_snapshots (post_id, collected_at);

create table if not exists account_snapshots (
  id              bigserial primary key,
  account_id      int not null references accounts(id),
  collected_at    timestamptz not null default now(),
  followers_count bigint,
  media_count     bigint,
  raw             jsonb
);

create table if not exists reviews (
  id              serial primary key,
  post_id         int not null references posts(id) on delete cascade,
  checkpoint      text not null,
  created_at      timestamptz not null default now(),
  classification  text not null check (classification in
                  ('breakout','above','typical','below','underperform','baseline_building')),
  performance_index numeric,            -- views / median views of comparable posts
  percentile      numeric,
  comparables_n   int,
  metrics         jsonb,                -- snapshot + derived rates used
  benchmarks      jsonb,                -- medians of comparable posts
  flags           text[] default '{}',  -- e.g. weak_hook, low_completion
  observations    text,                 -- observed evidence only
  explanations    text,                 -- inferred, explicitly hypotheses
  recommended_changes text,
  decision        text not null check (decision in ('replicate','modify','retest','observe','discontinue')),
  reviewer        text not null,        -- 'rules' or model id
  unique (post_id, checkpoint)
);

-- Creative intelligence: lessons accumulate support/contradiction across reviews.
create table if not exists lessons (
  id               serial primary key,
  lesson_key       text unique,          -- dedupe key, e.g. 'hook_style:absurd_rule:+'
  category         text not null check (category in
                   ('hook','format','duration','visual','audio','narration','pacing','ending',
                    'caption','timing','branding','series','mechanism','other')),
  statement        text not null,
  evidence         jsonb default '[]',   -- [{review_id, content_id, metric, value}]
  confidence       text not null default 'low' check (confidence in ('low','medium','high')),
  status           text not null default 'hypothesis'
                   check (status in ('hypothesis','supported','refuted','retired')),
  support_count    int not null default 1,
  contradict_count int not null default 0,
  first_seen       timestamptz not null default now(),
  last_updated     timestamptz not null default now()
);

create table if not exists experiments (
  id             serial primary key,
  name           text not null,
  hypothesis     text not null,
  variable       text not null,
  variants       jsonb not null,
  success_metric text not null,
  min_samples    int not null default 3,
  status         text not null default 'planned' check (status in ('planned','running','concluded','abandoned')),
  result         text,
  started_at     timestamptz,
  ended_at       timestamptz
);
create table if not exists content_experiments (
  content_id    text references content(content_id),
  experiment_id int references experiments(id),
  variant       text not null,
  primary key (content_id, experiment_id)
);

create table if not exists costs (
  id          serial primary key,
  incurred_on date not null,
  vendor      text not null,
  category    text not null,             -- subscription, api, generation, storage ...
  amount_usd  numeric not null,
  content_id  text references content(content_id),
  account_id  int references accounts(id),
  note        text
);

-- Publishing only happens from rows a human approved (approved_at not null).
create table if not exists publish_queue (
  id               serial primary key,
  content_id       text not null references content(content_id),
  account_id       int not null references accounts(id),
  video_url        text not null,
  caption          text not null,
  trial            boolean not null default false,
  scheduled_for    timestamptz not null,
  approved_by      text,
  approved_at      timestamptz,
  status           text not null default 'awaiting_approval'
                   check (status in ('awaiting_approval','approved','publishing','published','failed','cancelled')),
  container_id     text,
  platform_post_id text,
  attempts         int not null default 0,
  last_error       text,
  created_at       timestamptz not null default now()
);
-- duplicate-post prevention: one live publication per content per account
create unique index if not exists publish_once on publish_queue (content_id, account_id)
  where status in ('approved','publishing','published');

-- Encrypted credentials (long-lived tokens are refreshed by the job itself).
create table if not exists credentials (
  name        text primary key,
  secret_enc  bytea not null,           -- pgp_sym_encrypt(token, CREDENTIAL_KEY)
  expires_at  timestamptz,
  updated_at  timestamptz not null default now()
);

create table if not exists audit_log (
  id     bigserial primary key,
  at     timestamptz not null default now(),
  actor  text not null,
  action text not null,
  detail jsonb
);

-- ---------- views ----------
create or replace view v_latest_snapshot as
select distinct on (post_id) * from metric_snapshots order by post_id, collected_at desc;

create or replace view v_coverage as
select p.id as post_id, p.content_id, p.platform_post_id, p.published_at,
       count(j.*) filter (where j.status='done')    as done,
       count(j.*) filter (where j.status='pending' and j.due_at < now() - interval '2 hours') as overdue,
       count(j.*) filter (where j.status in ('failed','missed')) as failed,
       count(j.*) as scheduled,
       (select count(*) from reviews r where r.post_id = p.id) as reviews,
       p.content_id is null as unlinked
from posts p left join collection_jobs j on j.post_id = p.id
group by p.id;

-- Row level security: no anon/authenticated access; the job connects as the DB owner.
do $$ declare t text; begin
  foreach t in array array['accounts','content','posts','collection_jobs','metric_snapshots',
    'account_snapshots','reviews','lessons','experiments','content_experiments','costs',
    'publish_queue','credentials','audit_log'] loop
    execute format('alter table %I enable row level security', t);
  end loop;
end $$;

-- link to the video pipeline's production.json (video_id = story.id)
alter table content add column if not exists pipeline_video_id text;
alter table content add column if not exists file_sha256 text;
alter table content add column if not exists production jsonb;

-- Data fix (idempotent): Meta returned impossible zeros for reach/watch/skip on Reels with views.
update metric_snapshots set reach = null, avg_watch_time_ms = null, total_watch_time_ms = null,
       skip_rate = null,
       unavailable = (select array(select distinct unnest(coalesce(unavailable,'{}') ||
                      array['reach','ig_reels_avg_watch_time','ig_reels_video_view_total_time','reels_skip_rate'])))
 where views > 0 and reach = 0;
