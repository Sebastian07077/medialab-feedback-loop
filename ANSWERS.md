# Feedback loop: the 10 questions (13 Dec 2026)

Verified = checked in Meta/vendor docs today. Measured = tested here. Estimate = my number.

1. **What I can do now.** Write and test code, schema, reviews, briefs, reports (done: see README).
   Run reviews and write briefs inside a session. I **cannot** reach graph.instagram.com or
   Supabase from my cloud workspace (measured: the network blocks both), so live collection must
   run elsewhere.
2. **Additional software.** Postgres (Supabase free), a scheduler (GitHub Actions, free on a
   private repo), Python 3.11+. Not needed: n8n (Starter is EUR 20/mo billed annually, 2.5k runs;
   adds cost and a second source of truth), Cowork scheduling (only runs while your computer is on,
   too unreliable for 1-hour checkpoints).
3. **Account authorization (you).** Instagram Professional account; Meta developer app;
   token with instagram_business_basic + instagram_business_manage_insights
   (+ instagram_business_content_publish for API posting); Supabase and GitHub accounts.
4. **API access.** Instagram API with Instagram Login (verified: no Facebook Page needed).
   Own-account use = Standard Access, no App Review (verified). Optional Claude API key.
5. **Custom development.** All of it, already built: collector, scheduler, reviewer, lesson
   store, brief, publisher, reports. Still to build: TikTok collector (separate API and audit),
   retention-curve-by-scene mapping (Meta gives no per-second retention via API).
6. **Automatic once live.** New-post detection, 1h/6h/24h/48h/72h/7d/30d snapshots, retries,
   missed-checkpoint marking, reviews, lessons, daily report, creative brief, weekly backup,
   token refresh, approved publishing.
7. **Manual (you).** One-time setup (~45 min). Approving each publish (or posting by hand).
   Registering each video takes one command and I can do it when I render. Reading the daily
   report. Anything public: replies, sponsor contact, account changes.
8. **Cost (estimate).** Meta API $0, Supabase $0, GitHub Actions $0 (~720 of 2,000 free min),
   video hosting for API publishing $0 (Supabase Storage 1 GB, delete after posting),
   Claude reviews ~$5/mo (60 videos x 2 Claude reviews x ~$0.045; other reviews are rule-based).
   **Total ~$5/mo.** With the ~$126 already planned that is ~$131 of $150. Supabase Pro ($25)
   or n8n would push us over budget, so neither is in the plan.
9. **Restrictions (verified).** 100 API-published posts per 24 h (we cap at 3). Video must sit at a
   public URL when publishing. Insights can lag up to 48 h; several Reel metrics are flagged
   "in development"; missing data returns empty, not 0. No follower-conversion, demographics or
   retention graph per Reel via API; `impressions` is gone for new media. Insights only for
   our own accounts, no competitor data. Tokens last 60 days. Supabase free pauses after a week
   idle (hourly job prevents it) and has no automatic backups (weekly pg_dump added).
   Our rule: secrets in GitHub secrets + encrypted DB column, never in code or logs.
10. **Immediately.** Today: the code exists and passes simulation. Within a day of your setup:
    live collection and reviews on every new Reel. Publishing via API: after we test one
    approved Trial Reel end to end.
