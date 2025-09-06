#search.py
from fixture import load_matchweek

def print_previous_matches(team, current_matchweek_no, count=5):
    start = max(0, current_matchweek_no - count - 1)
    end = current_matchweek_no - 1
    w, l, d, pt = 0, 0, 0, 0

    print(f"\n'{team.name}' previous {end-start} games:")
    for m in team.matches[start:end]:
        print(f"\t", end="")
        m.print(team)
        if m.FT == True:
            if m.home_team == team:
                if m.home_result == 'W':
                    w += 1
                    pt += 3
                elif m.home_result == 'L':
                    l += 1
                else:
                    d += 1
                    pt += 1
            else:
                if m.away_result == 'W':
                    w += 1
                    pt += 3
                elif m.away_result == 'L':
                    l += 1
                else:
                    d += 1
                    pt += 1
    print(f"\t\t\t\t\t{pt} pts, {w}-{d}-{l}(W-D-L)")

def searching(matchweeks):
    while True:
        matchweek_no = int(input("Search for matchweek ('0' to exit): "))
        if matchweek_no == 0:
            break

        matchweek = matchweeks[matchweek_no - 1]
        matchweek.print()


        while True:
            match_no = int(input("\nSearch for match ('0' to cancel): "))
            if match_no == 0:
                break

            match = matchweek.matches[match_no - 1]
            print()
            print(f"{match_no}.\t", match)

            home_team = match.home_team
            away_team = match.away_team

            print_previous_matches(home_team, matchweek_no)
            print_previous_matches(away_team, matchweek_no)



if __name__ == "__main__":
    matchweeks = [] 
    for i in range(1, 39):
        matchweeks.append(load_matchweek(i))

    searching(matchweeks)
