---
name: "reddit-content-humanizer"
description: "Turn your rough draft into a Reddit post or comment that fits the patterns found by Pattern Identifier, keeping your voice authentic"
category: "content-creation"
workspace-scoped: true
tags: ["reddit", "humanization", "content-refinement", "pattern-matching"]
relatedSkills: ["reddit-pattern-identifier"]
---

# Reddit Content Humanizer Skill

## What This Does

Takes your raw draft and turns it into an authentic Reddit post or comment that fits the patterns found by Pattern Identifier. The process is file-driven: read the patterns file, apply those patterns to your draft, keep your voice real, and save the result back into the same file.

## What You Need

1. **Patterns file**: `/data/<target>_patterns_<date>.md` (from Pattern Identifier)
2. **Your draft**: Raw thoughts or ideas (any format works)
3. **Format type**: Post or comment (you pick or we figure it out from patterns)

If the patterns file is stale, rerun Pattern Identifier first so the rewrite is based on current community behavior.

## Step 1: Pull Out the Patterns

Look at the patterns file and find:
- **Tone and voice**: How do people talk? Funny? Serious? Direct?
- **Format**: What kind of posts work? How long? What title style?
- **Topics**: What subjects get attention? What matters to this community?
- **What works**: What gets people to engage? What falls flat?

## Step 2: Read Your Draft

Look at what you wrote:
- **Main idea**: What are you really trying to say?
- **Key stuff**: Your main points and questions
- **Your voice**: How are you saying it right now?
- **What's missing**: What should be there based on the patterns?

## Step 3: Rewrite with Patterns in Mind

Here's how to rewrite it:
1. **Title**: Make it match the pattern style (tone, length, how it's set up)
2. **Content**: Structure it the way people usually post in this community
3. **Voice**: Add humor or directness or realness based on what works
4. **Topics**: Bring out the subjects that get attention
5. **Keep it real**: Your actual idea stays the same, don't over-polish
6. **Follow the rules**: Do what works, skip what doesn't

**Check your work**:
- Is this title right for this community?
- Does the tone match what you found?
- Does the format fit how posts work here?
- Do the topics match what gets engagement?
- Does it sound like you, not fake?
- Is your main message still there?

---

## Where to Save Your Work

Update `/data/<target>_patterns_<date>.md` (the same file from Pattern Identifier). Append this section to the end:

```markdown
---

## Generated Content

### Type
[Reddit Post | Comment]

### Title
[Humanized title matching identified patterns]

### Body
[Humanized content matching identified patterns]

### How We Did It
- **Patterns used**: [specific patterns from analysis]
- **Tone changes**: [tone level, humor, directness applied]
- **Format choice**: [why this format chosen]
- **Real or fake**: [genuine to this community/user? yes/no]

### Status
- **Status**: Ready for review / Finalized
```

---

## Example: From Draft to Real Post

**What the patterns said**:
```
### Tone and Voice
- Overall: Casual, self-aware, vulnerable
- Humor: Dark, ironic, self-mocking
- Directness: Blunt honesty

### Topics and Interest
- Main thing: Technical debt, AI tools (Claude/Cursor)
- What gets traction: Confessions get 500+ comments
```

**Your rough draft**:
```
I've been using Claude and Cursor for 6 months. My code works 
but it's a mess. Too many duplicate functions. New developers 
are confused. What do I do?
```

**What we made from it**:
```
### Title
The AI Debt Wall: When Your Vibe-Coded MVP Meets Your VP of Engineering

### Body
Anyone else hit that point where your AI-generated codebase was 
amazing for 6 months and then suddenly... isn't?

[... expanded with realness, dark humor, practical advice ...]

### How We Did It
- **Patterns used**: Vulnerable confession format plus practical advice
- **Tone changes**: Added self-aware humor ("AI debt wall"), directness
- **Format choice**: Self-post (gets engagement based on patterns)
- **Real or fake**: Yes. Sounds like genuine struggle, not sales talk

### Status
- **Status**: Ready for review
```

---

## How It Works

1. **You**: "Here's my draft: [raw thoughts]"
   - Send any format (bullet points, paragraph, random ideas)

2. **The humanizer**:
   - Reads `/data/<target>_patterns_<date>.md`
   - Checks your draft against patterns
   - Rewrites it for tone, format, and realness
   - Makes sure it matches patterns

3. **The output**:
   - Updates the same patterns file
   - Adds "Generated Content" section
   - You review and ask for changes if needed

4. **You use it**:
   - Copy the content into your own workflow
   - Post or reuse it manually if you choose
   - Update the status in the file

---

## Quick Checklist

| Step | What to Do |
|------|----------|
| **Read** | Get tone, format, topics from patterns file |
| **Analyze** | Find your real message and what you want to say |
| **Rewrite** | Use patterns to make the draft better |
| **Check** | Make sure tone, format, and realness work |
| **Save** | Add Generated Content section to patterns file |

---

## Things to Keep in Mind

- Patterns are a guide, not the rules. Some judgment needed
- Your real message comes first. Don't lose it to match patterns
- This is back and forth. You might ask for changes
- If patterns are old (30+ days), what works in the community might have changed
