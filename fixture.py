

"""
    1. 結束的比賽

    <div class="match-list-root__content">
        <div class="match-list">
            <div class="match-list__day">
                <div class="match-list__day-matches">
                    <div class="match-list__day-date-container">    # 日期
                        <a class="match-card">
                            <div class="match-card__info">
                                <div class="match-card__team match-card__team--home">
                                    <div class="match-card__team-name-container">
                                        <span class="match-card__team-name match-card__team-name--full">Manchester City</span>
                                        <span class="match-card__team-name match-card__team-name--short">Man City</span>
                                    <span class="match-card__team-badge">
                                <div class="match-card__score">
                                    <span class="match-card__score-label">4 - 2</span>
                                <div class="match-card__team match-card__team--away">
                                    <div class="match-card__team-name-container">
                                        <span class="match-card__team-name match-card__team-name--full">Manchester City</span>
                                        <span class="match-card__team-name match-card__team-name--short">Man City</span>
                                    <span class="match-card__team-badge">
                            <div class="match-card__status">        # 比賽: ongoint / FT
    
                            
    2. 還沒比的比賽
                        <a class="match-card">
                            <div class="match-card__info">
                                <div class="match-card__team match-card__team--home">
                                    <div class="match-card__team-name-container">
                                        <span class="match-card__team-name match-card__team-name--full">Manchester City</span>
                                        <span class="match-card__team-name match-card__team-name--short">Man City</span>
                                    <span class="match-card__team-badge">
                                <div class="match-card__kickoff">
                                    <span class="match-card__kickoff-time">19:30</span>
                                <div class="match-card__team match-card__team--away">
                                    <div class="match-card__team-name-container">
                                        <span class="match-card__team-name match-card__team-name--full">Manchester City</span>
                                        <span class="match-card__team-name match-card__team-name--short">Man City</span>
                                    <span class="match-card__team-badge">
                            <div class="match-card__status">        # 比賽: ongoint / FT

"""

# fixture.py
import time, os
from bs4 import BeautifulSoup


####################
#       Team       #
####################
class Team:
    def __init__(self, name, short_name):
        self.name = name
        self.short_name = short_name
        self.matches = []  # List of Match

    def print_matches(self):
        print(f"{self.name} matches:")
        for match in self.matches:
            match.print(self)
####################



####################
#      Match       #
####################
class Match:
    def __init__(self, home_team, away_team, score, kickoff_time):
        self.home_team = teams[home_team]
        self.away_team = teams[away_team]

        if score is not None:
            self.FT = True
            score = score.text
            self.home_score, self.away_score = map(int, score.split(" - "))   # "4 - 2" -> ["4", "2"] -> [4, 2]
            if self.home_score > self.away_score:
                self.home_result = "W"
                self.away_result = "L"
            elif self.home_score < self.away_score:
                self.home_result = "L"
                self.away_result = "W"
            else:
                self.home_result = "D"
                self.away_result = "D"

        elif kickoff_time is not None:
            self.FT = False
            self.kickoff_time = kickoff_time.text

        else:
            raise ValueError("Either score or kickoff_time must be provided.")

        self.home_team.matches.append(self)
        self.away_team.matches.append(self)

    def __repr__(self):
        if self.FT:
            return f" ( {self.home_result} )  {self.home_team.short_name}  {self.home_score} - {self.away_score}  {self.away_team.short_name}  ( {self.away_result} )"
        else:
            return f"\t{self.home_team.short_name}  {self.kickoff_time}  {self.away_team.short_name} "

    def print(self, team):
        if self.FT:
            if team == self.home_team:
                print(f" ( {self.home_result} )  {self.home_team.short_name}  {self.home_score} - {self.away_score}  {self.away_team.short_name}")
            else:
                print(f"\t{self.home_team.short_name}  {self.home_score} - {self.away_score}  {self.away_team.short_name}  ( {self.away_result} )")
        else:
            if team == self.home_team:
                print(f" ( H )  {self.home_team.short_name}  {self.kickoff_time}  {self.away_team.short_name} ")
            else:
                print(f"\t{self.home_team.short_name}  {self.kickoff_time}  {self.away_team.short_name}  ( A ) ")
####################



####################
#    Matchweek     #
####################
class Matchweek:
    def __init__(self, no):
        self.no = no
        self.matches = []  # List of Match

    def print(self):
        print(f"\n\t======== Matchweek {self.no} ========\n")
        for i, match in enumerate(self.matches, start=1):
            print(f"{i}.\t", end="")            
            print(match)

    def import_matches(self):
        with open(f"raw/matchweek_{self.no}.html", "r", encoding="utf-8") as f:
            html = f.read()

        soup = BeautifulSoup(html, 'html.parser')
        match_htmls = soup.find_all('a', class_='match-card')

        for match_html in match_htmls:
            home_team_name = match_html.find('div', class_='match-card__team match-card__team--home').find('span', class_='match-card__team-name match-card__team-name--full').text
            away_team_name = match_html.find('div', class_='match-card__team match-card__team--away').find('span', class_='match-card__team-name match-card__team-name--full').text
            score = match_html.find('span', class_='match-card__score-label')
            kickoff_time = match_html.find('span', class_='match-card__kickoff-time')

            m = Match(home_team_name, away_team_name, score, kickoff_time)

            self.matches.append(m)
####################



####################
#      Season      #
####################
class Season:
    def __init__(self):
        self.matchweeks = []  # List of Matchweek
####################





names = ["Arsenal", "Aston Villa", "Bournemouth", "Brentford", "Brighton and Hove Albion",
         "Burnley", "Chelsea", "Crystal Palace", "Everton", "Fulham",
         "Leeds United", "Liverpool", "Manchester City", "Manchester United", "Newcastle United",
         "Nottingham Forest", "Sunderland", "Tottenham Hotspur", "West Ham United", "Wolverhampton Wanderers"]

short_names = ["ARS", "AVL", "BOU", "BRE", "BHA", 
               "BUR", "CHE", "CRY", "EVE", "FUL",
               "LEE", "LIV", "MCI", "MUN", "NEW",
               "NFO", "SUN", "TOT", "WHU", "WOL"]

teams = {name: Team(name, short_name) for name, short_name in zip(names, short_names)}


# matchweeks = [Matchweek(i) for i in range(1, 39)]


def load_matchweek(no):
    mw = Matchweek(no)
    mw.import_matches()
    return mw