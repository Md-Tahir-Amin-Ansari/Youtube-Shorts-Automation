
import os
import sys
import csv
from datetime import datetime, timedelta

# Fix Windows cp1252 console emoji crash
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Add pipeline to path
sys.path.append(os.path.join(os.path.dirname(__file__), "pipeline"))

from yt_publisher import get_analytics_service, get_authenticated_service

# -------------------------------------------------------------------
# QUERIES
# -------------------------------------------------------------------

def pull_stats(analytics, start_date, end_date):
    """Channel-level daily metrics."""
    print(f"--- Fetching daily channel stats: {start_date} to {end_date} ---")
    try:
        return analytics.reports().query(
            ids='channel==MINE',
            startDate=start_date,
            endDate=end_date,
            metrics='views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,shares,likes,comments',
            dimensions='day'
        ).execute()
    except Exception as e:
        print(f"Daily stats query failed: {e}")
        return None

def pull_impressions(analytics, start_date, end_date):
    """Impressions and CTR — thumbnail/title performance."""
    print("--- Fetching impressions + CTR ---")
    try:
        # Note: impressions/CTR might not be available for all channels/Shorts via API
        return analytics.reports().query(
            ids='channel==MINE',
            startDate=start_date,
            endDate=end_date,
            metrics='views,impressions,impressionClickThroughRate',
            dimensions='day'
        ).execute()
    except Exception as e:
        print(f"  (Impressions data unavailable: {e})")
        return None

def pull_per_video(analytics, start_date, end_date):
    """Per-video performance breakdown, sorted by views."""
    print("--- Fetching per-video stats ---")
    try:
        return analytics.reports().query(
            ids='channel==MINE',
            startDate=start_date,
            endDate=end_date,
            metrics='views,estimatedMinutesWatched,averageViewPercentage,likes,shares,subscribersGained',
            dimensions='video',
            sort='-views',
            maxResults=30
        ).execute()
    except Exception as e:
        print(f"Per-video query failed: {e}")
        return None

def pull_traffic_sources(analytics, start_date, end_date):
    """How viewers are finding the videos."""
    print("--- Fetching traffic sources ---")
    try:
        return analytics.reports().query(
            ids='channel==MINE',
            startDate=start_date,
            endDate=end_date,
            metrics='views',
            dimensions='insightTrafficSourceType',
            sort='-views'
        ).execute()
    except Exception as e:
        print(f"Traffic source query failed: {e}")
        return None

def pull_demographics(analytics, start_date, end_date):
    """Age and gender breakdown."""
    try:
        return analytics.reports().query(
            ids='channel==MINE',
            startDate=start_date,
            endDate=end_date,
            metrics='viewerPercentage',
            dimensions='ageGroup,gender'
        ).execute()
    except Exception as e:
        print(f"Demographics query failed (likely low data): {e}")
        return None

def pull_countries(analytics, start_date, end_date):
    """Top 5 countries by views."""
    try:
        return analytics.reports().query(
            ids='channel==MINE',
            startDate=start_date,
            endDate=end_date,
            metrics='views',
            dimensions='country',
            sort='-views',
            maxResults=5
        ).execute()
    except Exception as e:
        print(f"Country query failed: {e}")
        return None

def get_video_titles(youtube, video_ids):
    """Fetch video titles from YouTube Data API."""
    if not video_ids:
        return {}
    try:
        resp = youtube.videos().list(
            part='snippet',
            id=','.join(video_ids),
            maxResults=50
        ).execute()
        return {item['id']: item['snippet']['title'] for item in resp.get('items', [])}
    except Exception as e:
        print(f"Title fetch failed: {e}")
        return {}

# -------------------------------------------------------------------
# DISPLAY + SAVE
# -------------------------------------------------------------------

TRAFFIC_SOURCE_LABELS = {
    'YT_SEARCH':            'YouTube Search',
    'SUGGESTED_VIDEOS':     'Suggested Videos',
    'BROWSE_FEATURES':      'Browse / Home Feed',
    'EXTERNAL':             'External (Social etc.)',
    'NO_LINK_EMBEDDED':     'Embedded',
    'DIRECT_OR_UNKNOWN':    'Direct / Unknown',
    'NOTIFICATION':         'Notifications',
    'PLAYLIST':             'Playlist',
    'YT_CHANNEL':           'Channel Page',
    'SHORTS':               'Shorts Feed',
}

def display_and_save(data, impressions_data, per_video_data, demo_data, country_data, traffic_data, video_titles):
    if not data or 'rows' not in data:
        print("No data available for this period.")
        return

    rows = data['rows']
    total_views    = sum(r[1] for r in rows)
    total_minutes  = sum(r[2] for r in rows)
    total_subs     = sum(r[5] for r in rows)
    total_shares   = sum(r[6] for r in rows) if len(rows[0]) > 6 else 0
    total_likes    = sum(r[7] for r in rows) if len(rows[0]) > 7 else 0
    total_comments = sum(r[8] for r in rows) if len(rows[0]) > 8 else 0
    active_rows    = [r for r in rows if r[1] > 0]
    avg_retention  = sum(r[4] for r in active_rows) / len(active_rows) if active_rows else 0

    print("\n" + "="*55)
    print("  CHANNEL PERFORMANCE REPORT")
    print("="*55)
    print(f"  Total Views:       {int(total_views):,}")
    print(f"  Watch Time:        {round(total_minutes/60, 2)} hours")
    print(f"  Subs Gained:       {int(total_subs)}")
    print(f"  Avg Retention:     {round(avg_retention, 1)}%")
    print(f"  Total Likes:       {int(total_likes):,}")
    print(f"  Total Shares:      {int(total_shares):,}")
    print(f"  Total Comments:    {int(total_comments):,}")
    if total_views:
        eng_rate = ((total_likes + total_comments + total_shares) / total_views) * 100
        print(f"  Engagement Rate:   {round(eng_rate, 2)}% (total eng/views)")

    # Impressions + CTR
    if impressions_data and 'rows' in impressions_data:
        total_imp = sum(r[2] for r in impressions_data['rows'] if len(r) > 2)
        avg_ctr   = sum(r[3] for r in impressions_data['rows'] if len(r) > 3)
        avg_ctr  /= len(impressions_data['rows']) if impressions_data['rows'] else 1
        print(f"\n--- Impressions & CTR ---")
        print(f"  Total Impressions: {int(total_imp):,}")
        print(f"  Avg CTR:           {round(avg_ctr*100, 2)}%")

    # Traffic sources
    if traffic_data and 'rows' in traffic_data:
        print(f"\n--- Traffic Sources ---")
        for r in traffic_data['rows']:
            label = TRAFFIC_SOURCE_LABELS.get(r[0], r[0])
            pct   = (r[1] / total_views * 100) if total_views else 0
            print(f"  {label:<25} {int(r[1]):>5} views  ({round(pct,1)}%)")

    # Countries
    if country_data and 'rows' in country_data:
        print(f"\n--- Top Countries ---")
        for r in country_data['rows']:
            pct = (r[1] / total_views * 100) if total_views else 0
            print(f"  {r[0]:<6} {int(r[1]):>5} views  ({round(pct,1)}%)")

    # Demographics
    if demo_data and 'rows' in demo_data:
        print(f"\n--- Audience Profile ---")
        for r in sorted(demo_data['rows'], key=lambda x: x[2], reverse=True)[:6]:
            gender = "Female" if r[1] == 'female' else "Male"
            print(f"  {gender:<8} {r[0]:<12} {round(r[2], 1)}%")

    # Per-video breakdown
    if per_video_data and 'rows' in per_video_data:
        print(f"\n--- Per-Video Performance (top {len(per_video_data['rows'])}) ---")
        print(f"  {'Title':<45} {'Views':>6}  {'Ret%':>5}  {'Likes':>5}  {'Subs':>4}")
        print(f"  {'-'*45} {'-'*6}  {'-'*5}  {'-'*5}  {'-'*4}")
        for r in per_video_data['rows']:
            vid_id = r[0]
            title  = video_titles.get(vid_id, vid_id)[:44]
            views  = int(r[1])
            ret    = round(r[3], 1)
            likes  = int(r[4])
            subs   = int(r[6])
            print(f"  {title:<45} {views:>6,}  {ret:>5}%  {likes:>5}  {subs:>4}")

    # Save CSVs
    folder = "Analytical"
    os.makedirs(folder, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')

    # Daily stats CSV
    daily_path = os.path.join(folder, f"stats_{timestamp}.csv")
    with open(daily_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['day', 'views', 'estimatedMinutesWatched', 'averageViewDuration',
                         'averageViewPercentage', 'subscribersGained', 'shares', 'likes', 'comments'])
        writer.writerows(rows)

    # Per-video CSV
    if per_video_data and 'rows' in per_video_data:
        video_path = os.path.join(folder, f"per_video_{timestamp}.csv")
        with open(video_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['video_id', 'title', 'views', 'estimatedMinutesWatched',
                             'averageViewPercentage', 'likes', 'shares', 'subscribersGained'])
            for r in per_video_data['rows']:
                vid_id = r[0]
                title  = video_titles.get(vid_id, '')
                writer.writerow([vid_id, title] + r[1:])
        print(f"\n  Daily CSV:     {daily_path}")
        print(f"  Per-video CSV: {video_path}")
    else:
        print(f"\n  Daily CSV: {daily_path}")

    # Update history log
    history_file = "ANALYTICS_HISTORY.md"
    if not os.path.exists(history_file):
        with open(history_file, 'w', encoding='utf-8') as f:
            f.write("# Analytics History Log\n\n")
            f.write("| Date | Views | Watch (H) | Subs | Retention | Likes |\n")
            f.write("| :--- | :--- | :--- | :--- | :--- | :--- |\n")
    with open(history_file, 'a', encoding='utf-8') as f:
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        f.write(f"| {date_str} | {int(total_views):,} | {round(total_minutes/60, 1)} | {int(total_subs)} | {round(avg_retention,1)}% | {int(total_likes):,} |\n")


# -------------------------------------------------------------------
# MAIN
# -------------------------------------------------------------------

def main():
    try:
        analytics = get_analytics_service()
        youtube   = get_authenticated_service()

        end_date   = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=29)).strftime("%Y-%m-%d")

        data         = pull_stats(analytics, start_date, end_date)
        impressions  = pull_impressions(analytics, start_date, end_date)
        per_video    = pull_per_video(analytics, start_date, end_date)
        traffic      = pull_traffic_sources(analytics, start_date, end_date)
        demo         = pull_demographics(analytics, start_date, end_date)
        countries    = pull_countries(analytics, start_date, end_date)

        # Fetch titles for per-video data
        video_titles = {}
        if per_video and 'rows' in per_video:
            video_ids    = [r[0] for r in per_video['rows']]
            video_titles = get_video_titles(youtube, video_ids)

        display_and_save(data, impressions, per_video, demo, countries, traffic, video_titles)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
