---
name: "reddit-pattern-identifier"
description: "Analyze Reddit subreddits or users to identify content patterns, interests, and engagement drivers for personalized content creation"
category: "content-analysis"
workspace-scoped: true
tags: ["reddit", "pattern-analysis", "user-insights", "community-analysis"]
---

# Reddit Pattern Identifier Skill

## Purpose

Analyze Reddit communities (subreddits) or users via MCP tool calls. Extract and document patterns (no content generation). Save patterns-only document to `/data/<target>_patterns_<date>.md` for use by Content Humanizer skill.

## Execution

### Step 1: Determine Target Type
- **Subreddit**: `r/[name]` → Analyze community
- **User**: `u/[username]` → Analyze posting history

### Step 2: Fetch Data via MCP Tools

**For Subreddits:**
```
mcp_reddit-mcp-se_get_subreddit_posts_mcp(subreddit, category="hot", limit=20)
mcp_reddit-mcp-se_get_subreddit_posts_mcp(subreddit, category="top", time_filter="month", limit=15)
mcp_reddit-mcp-se_get_post_thread_mcp(post_id, comment_limit=10) — for 2-3 top posts
```

**For Users:**
```
mcp_reddit-mcp-se_get_user_profile_mcp(username)
mcp_reddit-mcp-se_get_user_activity_mcp(username, activity_type="overview", limit=30)
```

### Step 3: Extract Patterns

**For Subreddits** — Analyze across 25-35 posts/comments:
- **Format**: Self-post? Link? Image/meme? Question?
- **Title**: Length, tone, structure (question vs. declarative)
- **Tone**: Casual? Formal? Humorous? Self-aware?
- **Topics**: What themes recur? What drives engagement?
- **Engagement**: What gets upvotes vs. comments?
- **Values**: What's celebrated in top posts?

**For Users** — Analyze across 20-30 posts/comments:
- **Style**: Formal, casual, technical, humorous?
- **Interests**: What topics dominate?
- **Patterns**: Ask questions? Share insights? Tell stories?
- **Tone**: Consistent across contexts?
- **Authority**: What domains do they discuss?
- **Role**: Questioner, mentor, debater, creator?


---

## Output Format

**Location**: `/data/<target>_patterns_<date>.md`  
**Example**: `/data/vibecoding_patterns_2026-05-16.md`

```markdown
# Pattern Analysis: [r/subreddit or u/username]

## Target
- **Type**: [Subreddit | User]
- **Name**: [r/subreddit | u/username]
- **Analyzed**: [date]
- **Sample**: [N posts analyzed]

## Patterns Identified

### Format & Structure
- **Dominant format**: [self-post | link | image | question | discussion]
- **Title style**: [short/punchy | long/descriptive | question-based | declarative]
- **Length**: Short (<50 words) | Medium (50-150) | Long (150+)
- **Formatting**: [bullet points | headers | code blocks | minimal]

### Tone & Voice
- **Overall**: [casual | formal | humorous | technical | urgent | vulnerable]
- **Humor**: [absent | subtle | frequent | dark/ironic | self-deprecating]
- **Directness**: [blunt | diplomatic | questioning | assertive]

### Topics & Interests
- **Primary themes**: [theme1, theme2, theme3] with typical post count
- **Secondary themes**: [theme4, theme5]
- **Engagement pattern**: [e.g., "questions get 3x more comments than announcements"]

### Community/User Behavior
- **Role**: [creator | questioner | mentor | debater | commenter]
- **Frequency**: [daily | weekly | sporadic]
- **Values**: [what resonates in top posts/comments]

### High-Engagement Examples
- **[Post Title]**: Why it worked (tone + format + topic)
- **[Post Title]**: Why it worked (tone + format + topic)
- **[Post Title]**: Why it worked (tone + format + topic)

## Dos & Don'ts
- **Do**: [what works]
- **Don't**: [what to avoid]

## Next Step
Use patterns file with Content Humanizer skill to transform user drafts.
```

---

## Tools Required

- `get_subreddit_posts(subreddit, category, limit)` — Fetch subreddit posts
- `search_subreddit(subreddit, query, sort, time_filter, limit)` — Search within subreddit
- `get_post_thread(post_id, comment_limit, sort)` — Fetch post and top comments
- `get_user_profile(username)` — Fetch user profile info
- `get_user_activity(username, activity_type, limit)` — Fetch user's recent activity

---

## MCP Tools to Call

| Tool | Purpose |
|------|---------|
| `mcp_reddit-mcp-se_get_subreddit_posts_mcp` | Fetch hot/top posts |
| `mcp_reddit-mcp-se_get_post_thread_mcp` | Fetch post + comments |
| `mcp_reddit-mcp-se_get_user_profile_mcp` | Fetch user karma/profile |
| `mcp_reddit-mcp-se_get_user_activity_mcp` | Fetch user posts/comments |

---

## Workflow Summary

1. **User requests**: "Analyze r/[subreddit]" or "Analyze u/[username]"
2. **Call MCP tools** → Fetch posts, comments, user activity
3. **Extract patterns** → Format, tone, topics, engagement drivers
4. **Save to `/data/`** → Create `<target>_patterns_<date>.md`
5. **Output**: Patterns-only document (no content generation)

---

## Example: Pattern Analysis Output

```markdown
# Pattern Analysis: r/vibecoding

## Target
- **Type**: Subreddit
- **Name**: r/vibecoding
- **Analyzed**: May 16, 2026
- **Sample**: 35 posts

## Patterns Identified

### Format & Structure
- **Dominant format**: Self-posts (confessions) + Images (humor)
- **Title style**: Problem-focused, short + sarcasm marker ("/s")
- **Length**: 5-15 words typical
- **Formatting**: Minimal; mostly raw text

### Tone & Voice
- **Overall**: Casual, self-aware, vulnerable
- **Humor**: Dark, ironic, self-deprecating
- **Directness**: Blunt honesty; no corporate speak

### Topics & Interests
- **Primary**: Technical debt, AI tools (Claude/Cursor), rapid dev
- **Secondary**: Security mishaps, scaling problems, hiring nightmares
- **Engagement pattern**: Questions get 1k+ comments; memes get 5k+ upvotes

### Community Behavior
- **Role**: Developers sharing real struggles
- **Frequency**: Multiple posts daily
- **Values**: Honesty > perfection; practical > theoretical

### High-Engagement Examples
- "vibe coded for 6 months. my codebase is a disaster." (641 comments)
  → Why: Honest confession about a universal problem
- "Just vibe coded my own 2fa, what do you guys think? /s" (5.2k upvotes)
  → Why: Dark humor about real security concerns
- "Name an IDE better than VS Code?" (1.1k comments)
  → Why: Open question format drives debate

## Dos & Don'ts
- **Do**: Share real problems, be vulnerable, use dark humor, ask genuine questions
- **Don't**: Corporate marketing, false positivity, theoretical rambling, gatekeeping
```

---

## Limitations

- Analysis based on 20-35 samples; patterns evolve over time
- Correlation ≠ causation; external factors influence engagement
- API data may be 5-15 minutes delayed

---

## Quick Start

```
Analyze r/[subreddit] for patterns → Fetch data → Extract patterns → Save to /data/
```

Invoke with:
```
Use reddit-pattern-identifier to analyze r/[subreddit] 
(or u/[username]) and save pattern analysis to /data/.
```
