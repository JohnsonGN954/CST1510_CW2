"""
summary.py - a class that answers questions about the COVID-19 records.

HealthSummary wraps the records table (a pandas DataFrame) and bundles the questions
the Dashboard asks: totals, the fatality rate, a table per continent and the top countries.
"""


class HealthSummary:
    """Holds the records and answers questions about cases and deaths."""

    REQUIRED = ("country", "continent", "cases", "deaths")

    def __init__(self, records):
        missing = [column for column in self.REQUIRED if column not in records.columns]
        if missing:
            raise ValueError(f"The records are missing these columns: {missing}")
        # keep only complete rows, so every calculation below can trust the numbers
        self.records = records.dropna(subset=["continent", "cases", "deaths"])

    @staticmethod
    def fatality_rate(cases, deaths):
        """Deaths as a percentage of cases. Returns 0.0 when there are no cases."""
        if cases == 0:
            return 0.0
        return round(deaths / cases * 100, 2)

    def continents(self):
        """The continent names in the data, sorted."""
        return sorted(self.records["continent"].unique())

    def for_continent(self, continent):
        """A NEW HealthSummary for one continent. 'All' (or None) returns this one."""
        if continent in (None, "All"):
            return self
        return HealthSummary(self.records[self.records["continent"] == continent])

    def totals(self):
        """Headline numbers: how many countries, total cases, total deaths, fatality rate."""
        cases = int(self.records["cases"].sum())
        deaths = int(self.records["deaths"].sum())
        return {
            "countries": len(self.records),
            "cases": cases,
            "deaths": deaths,
            "fatality_rate": self.fatality_rate(cases, deaths),
        }

    def by_continent(self):
        """One row per continent: countries, cases, deaths and fatality_rate."""
        table = self.records.groupby("continent").agg(
            countries=("country", "count"),
            cases=("cases", "sum"),
            deaths=("deaths", "sum"),
        )
        table["fatality_rate"] = [
            self.fatality_rate(cases, deaths) for cases, deaths in zip(table["cases"], table["deaths"])
        ]
        return table

    def top_countries(self, measure="deaths", n=10):
        """The n countries with the highest 'cases' or 'deaths'."""
        if measure not in ("cases", "deaths"):
            raise ValueError("measure must be 'cases' or 'deaths'")
        return self.records.nlargest(n, measure)[["country", measure]]
