"""The DataSet class used by the dashboard."""
from app_model.models import Earthquake


class DataSet:
    def __init__(self, df):
        self.df = df

    @property
    def number_columns(self):
        return [c for c in self.df.select_dtypes("number").columns if c != "row_id"]

    @property
    def text_columns(self):
        return list(self.df.select_dtypes(exclude="number").columns)

    def is_empty(self):
        return self.df.empty

    def filter_by(self, column, values):
        """Return a NEW DataSet; this one is not changed."""
        return DataSet(self.df[self.df[column].isin(values)])

    def drop_missing(self, column):
        return DataSet(self.df.dropna(subset=[column]))

    def summary(self, column):
        return {"rows": len(self.df),
                "average": round(float(self.df[column].mean()), 2),
                "highest": float(self.df[column].max())}

    def count_by(self, category):
        return self.df.groupby(category).size()

    def average_by(self, category, value):
        return self.df.groupby(category)[value].mean()

    def top(self, category, value, n=5):
        return self.average_by(category, value).sort_values(ascending=False).head(n)

    def earthquakes(self):
        """Turn every row into an Earthquake object."""
        return [Earthquake.from_row(row) for row in self.df.to_dict("records")]

    def strongest(self):
        """The Earthquake with the highest magnitude, or None if there is none."""
        known = self.drop_missing("magnitude")
        if known.is_empty():
            return None
        return max(known.earthquakes(), key=lambda quake: quake.magnitude)
