-- The whole database. Apply it with: npx wrangler d1 execute posters --remote --file server/schema.sql
-- first.sql then hangs the first twelve posters.
create table if not exists wall (            -- versions of live posters that somebody kept
  id     integer primary key,
  poster text    not null,
  seed   integer not null,                   -- the poster and this number redraw it exactly
  hung   text    not null default (datetime('now')),
  unique (poster, seed)
);
create table if not exists messages (        -- what people wrote in the form
  id      integer primary key,
  name    text not null,
  email   text not null,
  body    text not null,
  sent    text not null default (datetime('now')),
  seen    integer not null default 0
);
create table if not exists visits (          -- how often somebody did something today, so that nobody does it too often
  who text    not null,                      -- a hash that changes every day; never an address
  day text    not null,
  n   integer not null default 1,
  primary key (who, day)
);
