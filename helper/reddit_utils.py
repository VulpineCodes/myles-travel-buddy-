import os
import praw

def get_reddit_comments(country_name, limit=5):
    try:
        reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "ai-cultural-bot"),
        )
        results = []
        for submission in reddit.subreddit("all").search(country_name, limit=limit):
            submission.comments.replace_more(limit=0)
            for comment in submission.comments[:3]:
                clean = comment.body.replace("\n", " ").strip()
                results.append(f"- {clean[:200]}")
            if len(results) >= limit:
                break
        return results
    except Exception as e:
        return [f"Reddit API error: {e}"] 