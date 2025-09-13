import os, json, re
from datetime import datetime
from dateutil import parser as dateparser
from bs4 import BeautifulSoup
from zoneinfo import ZoneInfo


# 把文字取出，去掉可能的多餘空白
def safe_text(elment):
    if elment is None:
        return None
    text = elment.get_text(separator=" ", strip=True)
    return re.sub(r'\s+', ' ', text)  # 把多個空白字元換成一個空白


def parse_score_text(score_text):
    if not score_text:
        return None, None
    score_text = score_text.strip()
    home_score, away_score = map(int, score_text.split(" - ")) 
    return home_score, away_score



def parse_kickoff_datetime(match_date_text, kickoff_text, default_tz='Europe/London'):
    """
    date_text: Sat 13 Sep
    time_text: 15:00
    """
    if not match_date_text and not kickoff_text:
        return None

    # Try combining heuristically
    combined = None
    try:
        if match_date_text and kickoff_text:
            combined = f"{match_date_text} {kickoff_text}"
            dt = dateparser.parse(combined, fuzzy=True)
        elif match_date_text:
            dt = dateparser.parse(match_date_text, fuzzy=True)
        else:
            dt = dateparser.parse(kickoff_text, fuzzy=True)
    except Exception:
        return None

    # If parsed dt is naive (no tzinfo), attach default timezone (e.g., Europe/London)
    if dt.tzinfo is None:
        try:
            dt = dt.replace(tzinfo=ZoneInfo(default_tz))
        except Exception:
            # fallback: leave naive (but better to set UTC)
            dt = dt.replace(tzinfo=ZoneInfo('UTC'))
    return dt






def import_matches_from_raw(matchweek_no, raw_dir="raw", parsed_dir="parsed", team_lookup=None, default_tz='Europe/London'):
    """
    把 raw 資料夾裡的 matchweek_{no}.html 轉到 parsed 資料夾變為 matchweek_{no}.json
    """
    
    # 1. raw 路徑
    raw_path = os.path.join(raw_dir, f"matchweek_{matchweek_no}.html")
    if not os.path.exists(raw_path):
        raise FileNotFoundError(raw_path)
    
    with open(raw_path, "r", encoding="utf-8") as f:
        html = f.read()        # 找到 html

    # 2. parse 找到的 html
    soup = BeautifulSoup(html, 'html.parser')
    match_cards = soup.select("a.match-card")
    matches = []        # 儲存已經 parsed 好的

    for card in match_cards:
        # 隊伍名字
        home_el = card.select_one(".match-card__team--home .match-card__team-name--full")   # el: element
        away_el = card.select_one(".match-card__team--away .match-card__team-name--full")
        home = safe_text(home_el)
        away = safe_text(away_el)

        # 分數, 比賽狀態
        score_el = card.select_one(".match-card__score-label")
        kickoff_el = card.select_one(".match-card__kickoff-time")
        fulltime_el = card.select_one(".match-card__full-time")

        raw_score_text = safe_text(score_el)
        raw_kickoff_text = safe_text(kickoff_el)

        home_score, away_score = parse_score_text(raw_score_text)
        status = 'FT' if fulltime_el else 'Scheduled'       # 目前只有設定FT或Scheduled, 沒有正在進行的狀態

        # 比賽時間
        date_container = card.find_previous_sibling("div", class_="match-list__day-date-container")
        date_el = date_container.select_one(".match-list__day-date")
        match_date_text = safe_text(date_el)

        dt = parse_kickoff_datetime(match_date_text, raw_kickoff_text, default_tz)
        kickoff_iso = dt.isoformat() if dt else None    # '2025-09-13T16:00:00+08:00'

        # 比賽編號      <a data-testid="matchCard" hredf="/en/match/2561926/arsenal-vs-liverpool" class="match-card">, use 2561926
        match_href = card.get('href', '')
        match_id = None
        m = re.search(r'/match/(\d+)', match_href)
        match_id = int(m.group(1))
        

        parsed = {
            "match_id": match_id,
            "home": home,
            "away": away,
            "home_score": home_score,
            "away_score": away_score,
            "raw_score_text": raw_score_text,
            "status": status,
            "kickoff": kickoff_iso,
            "update_at": datetime.now(tz=ZoneInfo('UTC')).isoformat()
        }


        # team_lookup 是一個 dict, key 是隊名, value 是隊伍物件
        if team_lookup:
            parsed['home_team'] = team_lookup.get(home)
            parsed['away_team'] = team_lookup.get(away)

        matches.append(parsed)

    # 3. parsed 路徑
    os.makedirs(parsed_dir, exist_ok=True)
    parsed_path = os.path.join(parsed_dir, f"matchweek_{matchweek_no}.json")
    result_obj = {
        "matchweek": matchweek_no,
        "matches": matches
    }

    tmp = parsed_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(result_obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, parsed_path)   # atomic replace
    
    
    return result_obj




if __name__ == "__main__":
    result = import_matches_from_raw(4)
    print("Parsed", len(result['matches']), "matches")