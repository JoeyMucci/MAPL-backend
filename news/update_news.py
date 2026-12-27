from league.models import *
from news.models import *
from news.serializers import *
from news.views import get_report_data
import datetime

BOUTS_IN_DAY = 48

def _ensure_reporters():
    reporters = Reporter.objects.all()

    if len(reporters) == 0:
        ari = Reporter(
            name = "Ari",
            description = '''An octopus mother and industrious reporter. Is motivated to always get the scoop on the latest happenings
            in the MAPL. Once held a pessimistic world view, but had a change of heart thanks to encounters with a kind soul.'''
        )

        patrick = Reporter(
            name = "Patrick",
            description = '''A scholarly bear and detailed reporter. Likes to use his extensive vocabulary and deep knowledge of
            the pebblers while reporting. In his free time, enjoys following or curating competitions of all varieties.'''
        )

        lippo = Reporter(
            name = "Lippo",
            description = '''An incredulous parrot and boisterous reporter. Often repeats details that are particularly amazing
            in his reporting. Some have speculated that he is related to a certain pebbler, although no one can say for sure.'''
        )

        Reporter.objects.bulk_create([ari, patrick, lippo])

def _ensure_referees():
    referees = Referee.objects.all()

    if len(referees) == 0:
        shaun = Referee(
            name = "Shaun",
            description = '''A shy guy and an inconspicuous referee. Overcomes his timid nature to educate on the rules of the MAPL and go on
            various adventures. Some of his past exploits include kart racing, game show hosting, and amateur athletics.'''
        )

        neville = Referee(
            name = "Neville",
            description = '''An airborne turtle and a strict referee. Enforces the rules of the MAPL expertly, understanding every nuance
            of how bouts are carried out. Throws spiky red objects whenever he needs to interject and make a ruling.'''
        )

        tickle = Referee(
            name = "Tickle",
            description = '''A walking time bomb and a concise referee. Excels at keeping things moving when on the job, communicating
            quickly and effectively. Is suprisingly laid back after his work is done.'''
        )

        Referee.objects.bulk_create([shaun, neville, tickle])

def update_news(y: int, m: int, d: int):
    _ensure_reporters()
    _ensure_referees()

    reports = Report.objects.all().filter(year=y, month=m, day=d)
    bouts = Bout.objects.filter(month=m, day=d, year=y, away_roll__isnull=False)

    if len(reports) == 0 and len(bouts) == BOUTS_IN_DAY:
        bouts_to_report = get_report_data(bouts, d)


        def get_author_name():
            day_of_week = datetime.date(y, m, d).strftime('%A')
            if day_of_week == "Tuesday" or day_of_week == "Thursday":
                return "Patrick"
            elif day_of_week == "Saturday" or day_of_week == "Sunday":
                return "Lippo"
            return "Ari"

        def get_author():
            return Reporter.objects.get(name=get_author_name())


        def get_title():
            author_name = get_author_name()
            month_name = datetime.date(1900, m, 1).strftime('%B')
            if author_name == "Patrick":
                return f"Patrick's Pedantic and Deterministic Report"
            elif author_name == "Lippo":
                return f"Lippo's Loud and Deterministic Report"
            elif author_name == "Ari":
                return f"Ari's Aquatic and Determistic Report"

        def get_intro():
            author_name = get_author_name()
            if author_name == "Patrick":
                return "Let me regale you with tales of the most fantastical pebbling events from this fine day."
            elif author_name == "Lippo":
                return "SQUAWK! SQUAWK! There were so many epic bouts and high pebble earnings today. I repeat, HIGH PEBBLE EARNINGS."
            elif author_name == "Ari":
                return "We had an exhilirating day of pebbling action in the MAPL. Let's dive in and get the scoop!"

        def get_close():
            author_name = get_author_name()
            if author_name == "Patrick":
                return "I, Patrick, your devoted scholarly bear, shall await the next opportunity for pebbling pontification with great anticipation."
            elif author_name == "Lippo":
                return "What a day, what a day, what a DAY. This has been Lippo, your most boisterous and magnificent parrot correspondent."
            elif author_name == "Ari":
                return "I, Ari the Octopus scrivener, cannot wait to see what comes next. The MAPL is heading somewhere truly spectacular, dear readers... so stay tuned!"

        def get_notable_circumstances():
            author_name = get_author_name()
            if author_name == "Patrick":
                return "Destiny and fate intertwined in this clash which had much intrigue"
            elif author_name == "Lippo":
                return "There was tons of absolute DRAMA coming into this contest"
            elif author_name == "Ari":
                return "This bout came with some extra interesting cirscumstances"

        def get_streaks():
            author_name = get_author_name()
            if author_name == "Patrick":
                return "The wheels of time are churning as a consequence of this most monumental contest"
            elif author_name == "Lippo":
                return "Incredible streaks resulted from this bout. Incredible streaks, I say"
            elif author_name == "Ari":
                return "The tides are leaning a certain way coming out of this one"

        def get_bout_description():
            author_name = get_author_name()
            if author_name == "Patrick":
                return "The bout unfurled thus"
            elif author_name == "Lippo":
                return "This matchup was INTENSE"
            elif author_name == "Ari":
                return "These are the details of the contest"

        def get_bout_summary(bout) -> str:
            away_name = bout["away"]["name"]
            home_name = bout["home"]["name"]
            paragraph = ""
            paragraph += f"{away_name} pebbled at {home_name} in the {bout["division"]} division."
            if len(bout["notable_circumstances"]) > 0:
                paragraph += f" {get_notable_circumstances()}: {"; ".join(bout["notable_circumstances"])}."
            event_line = f" {get_bout_description()}:"
            for initial_roll_line in bout["bout_events"]["initial_roll"].values():
                event_line += " " + initial_roll_line + ";"
            for quirk_activation in bout["bout_events"]["quirk_activations"].values():
                if quirk_activation:
                    event_line += " " + quirk_activation + ";"
            if bout["bout_events"]["away_ability_trigger"]:
                event_line += " " + bout["bout_events"]["away_ability_trigger"] + ";"
            if bout["bout_events"]["home_ability_trigger"]:
                event_line += " " + bout["bout_events"]["home_ability_trigger"] + ";"
            for result in bout["bout_events"]["results"].values():
                event_line += " " + result + ";"
            event_line = event_line[:-1] + "."
            paragraph += event_line

            if "updated_notable_streaks" in bout:
                streak_line = f" {get_streaks()}:"
                for streak_type, streak_data in bout["updated_notable_streaks"]["away"].items():
                    streak_line += f" {away_name} {streak_data["type"]} a {streak_type} streak of {streak_data["count"]} bouts;"
                for streak_type, streak_data in bout["updated_notable_streaks"]["home"].items():
                    streak_line += f" {home_name} {streak_data["type"]} a {streak_type} streak of {streak_data["count"]} bouts;"
                if streak_line != f" {get_streaks()}:":
                    streak_line = streak_line[:-1] + "."
                    paragraph += streak_line

            if "updated_ranking" in bout:
                ranking_line = ""
                away_dict = bout["updated_ranking"]["away"]
                home_dict = bout["updated_ranking"]["home"]
                ranking_line += f" {away_name}: {away_dict["ranking_change"]} ({away_dict["previous_rank"]}->{away_dict["updated_rank"]}); "
                ranking_line += f"{home_name}: {home_dict["ranking_change"]} ({home_dict["previous_rank"]}->{home_dict["updated_rank"]})."
                paragraph += ranking_line

            if "updated_division" in bout:
                division_line = ""
                division_line += f" {away_name}: {bout["updated_division"]["away"]}; "
                division_line += f"{home_name}: {bout["updated_division"]["home"]}."
                paragraph += division_line

            return paragraph

        essay = f"{get_intro()}\n\n\t"
        for idx, bout in enumerate(bouts_to_report):
            paragraph = get_bout_summary(bout)
            essay += paragraph
            essay += "\n\n\t"

        essay += get_close()

        Report.objects.create(
            author = get_author(),
            year = y,
            month = m,
            day = d,
            content = essay,
            title = get_title(),
        )
