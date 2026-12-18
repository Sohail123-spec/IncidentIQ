# Final submission checklist

Do not submit placeholders or claim a live Hindsight test that hasn't been run.

| Required entry | Action | URL to paste |
|---|---|---|
| GitHub repository / Google Drive link | Publish full extracted source repository and README; exclude .env, DB and secrets | [PUBLIC_REPO_URL] |
| LinkedIn social post | Publish reviewed post, include repo link in body; article and Hindsight links in comments; mention Code.in | [PUBLIC_LINKEDIN_POST_URL] |
| Article | Publish article publicly on Dev.to, Medium, Hashnode, Substack or LinkedIn Articles; embed diagram/screenshots and review code claims | [PUBLIC_ARTICLE_URL] |
| Video | Record live 2–5 minute 1080p screen demo with voiceover, upload publicly to YouTube | [PUBLIC_YOUTUBE_URL] |
| Reddit | Submit article as a Link post to an allowed subreddit, following current subreddit rules | [PUBLIC_REDDIT_POST_URL] |

## Sequence

1. Run offline tests, then configure real Hindsight.
2. Run live smoke test; for a separate live demo bank, exercise baseline → retained verified incident → recall/reflect. Capture real screenshots of baseline, retained record and recalled evidence. 
3. Create a public GitHub repository named IncidentIQ. Push the extracted folder, not the ZIP alone.
4. Personalize article and update live-test description to match actual output. Add real screenshots and the architecture diagram. Publish it on a platform that provides a public article link. Tag Code.in where applicable.
5. Replace placeholders, publish LinkedIn post; add article URL as first comment and Hindsight repo link as another comment.
6. Record the video using the provided script, upload publicly to YouTube, add thumbnail and public repo/article URLs.
7. Make a Reddit Link post with the article URL.
8. In a logged-out/private window, open all five actual links, verify viewing access, and paste them into submission fields.

## GitHub commands (from extracted IncidentIQ folder)
```powershell
git init
git add .
git commit -m "Build IncidentIQ incident memory agent"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/IncidentIQ.git
git push -u origin main
```
Create the empty remote repo first. Verify `git status` and the staged file list before committing. Never push .env or private incident data.

## Content rules
- English; individual article and LinkedIn post per team member, one team video.
- Article target 800–1,500 words, ideally 1,200–1,500 per guide's overlapping examples.
- Article and social post must not mention hackathon in body/title/hashtags.
- Use the three prescribed Hindsight and Vectorize links. Include actual code and before/after evidence; no unsupported metrics.
- Article should use relevant diagrams and real screenshots. Browser test capture is documented in README; screenshots must be captured locally after a live run.
- LinkedIn post: under 800 characters, 3–5 relevant hashtags at end.
- Video: 2–5 minutes, 1080p minimum, public YouTube URL. Use actual screen recording, not fabricated visuals.
